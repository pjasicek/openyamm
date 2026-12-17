#!/usr/bin/env python3
"""Thumb hold on the dagger clips (grip audit 2026-12-11, rows 22/23: thumb 1.2 cm R / 1.4 cm L off in Attack2, limit
0.8 cm). In the attack clips the fist is solved (thumb over the index, 0.04-0.07 cm) for most of the window where
the dagger shows, but the thumb opens before the dagger is hidden and closes after it appears: the failing frames
are the window's first and last few.

Correction, on the thumb's keys only (Thumb1-3 rotations of the dagger hand, 30 fps LINEAR keys). The shown window
comes from the dagger node's STEP scale keys: from the first key above 5 % of rest scale until the next hidden key.
The hold pose is the thumb's key at the middle of the window (the solved fist). Thumb1's angle off the hold, per key,
becomes: at most --theta deg (default 4) on the keys that bound the window; before it, a constant-speed close from the
clip's first key (kept) to theta on the last key at or before the first shown time; after it, a constant-speed open
from theta on the first hidden key to the clip's last key (kept). A key never moves further from the hold than the
original. The slerp weight toward the hold that gives that angle on Thumb1 is applied to Thumb1-3, so the chain moves
together and the clip keeps its motion away from the window; transitions into and out of the clip are unchanged.
With --delta (thumb_delta.json from thumb_solve.py), Thumb1 also gets the solved extra rotation (local,
right-multiplied: the thumb turned onto the grip) at full strength on the window's keys, ramped at constant speed to
nothing on the clip's first and last key.
Every other clip and joint is left as it is (a shared output accessor is split first).

Usage: thumb_hold.py <in glb> <out glb> R:Attack,Attack2,AttackRanged L:Attack,Attack2 [--theta 4] [--delta <json>]"""
import sys
from pathlib import Path

import json

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

IDENT = np.array([0.0, 0.0, 0.0, 1.0])
NODE = {'R': 'Ybasesword', 'L': 'Ybasedagger'}
THUMB = ('Thumb1', 'Thumb2', 'Thumb3')


def slerp(q0, q1, w):
    q0, q1 = q0 / np.linalg.norm(q0), q1 / np.linalg.norm(q1)
    if q0 @ q1 < 0:
        q1 = -q1
    d = float(np.clip(q0 @ q1, -1, 1))
    if d > 0.9995:
        q = q0 + w * (q1 - q0)
        return q / np.linalg.norm(q)
    th = np.arccos(d)
    return (np.sin((1 - w) * th) * q0 + np.sin(w * th) * q1) / np.sin(th)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    theta = float(sys.argv[sys.argv.index('--theta') + 1]) if '--theta' in sys.argv else 4.0
    if '--theta' in sys.argv:
        a.remove(sys.argv[sys.argv.index('--theta') + 1])
    deltas = {}
    if '--delta' in sys.argv:
        dpath = sys.argv[sys.argv.index('--delta') + 1]
        a.remove(dpath)
        deltas = {k: np.array(v['quat']) for k, v in json.load(open(dpath)).items() if 'quat' in v}
    src, dst, specs = a[0], a[1], a[2:]
    g = Glb(src)
    d = g.doc
    names = [n.get('name') for n in d['nodes']]
    anims = {x['name']: x for x in d['animations']}
    used = {}
    for an in d['animations']:
        for s in an['samplers']:
            used.setdefault(s['output'], set()).add(an['name'])
    for spec in specs:
        side, clips = spec.split(':')
        thumbs = [names.index(f'Bip01 {side} {t}') for t in THUMB]
        for clip in clips.split(','):
            an = anims[clip]
            chans = {(c['target']['node'], c['target']['path']): an['samplers'][c['sampler']] for c in an['channels']}
            sc = chans[(names.index(NODE[side]), 'scale')]
            st, sv = g.accessor(sc['input']), g.accessor(sc['output'])
            shown = np.abs(sv).max(1) > 0.05
            t0 = float(st[shown].min())
            later = st[(st > st[shown].max()) & ~shown]
            t1 = float(later.min()) if len(later) else float(st[-1])
            # weights from Thumb1 (the thumb's swing), applied to the whole chain
            s1 = chans[(thumbs[0], 'rotation')]
            kt, q1 = g.accessor(s1['input']), g.accessor(s1['output']).astype(float)
            ka = int(np.where(kt <= t0 + 1e-4)[0][-1])            # last key at or before the first shown time
            kb = int(np.where(kt >= t1 - 1e-4)[0][0]) if t1 < kt[-1] - 1e-4 else len(kt) - 1
            hold = q1[(ka + kb) // 2]
            orig = np.degrees(2 * np.arccos(np.clip(np.abs(q1 @ (hold / np.linalg.norm(hold))), 0, 1)))
            want = orig.copy()
            want[ka:kb + 1] = np.minimum(orig[ka:kb + 1], theta)
            if ka > 0:      # into the hold: constant speed from the clip's first key (kept) to theta at ka
                want[:ka + 1] = np.minimum(orig[:ka + 1], orig[0] + (theta - orig[0]) * np.arange(ka + 1) / ka)
            if kb < len(kt) - 1:    # out of it: constant speed from theta at kb to the clip's last key (kept)
                n = len(kt) - 1 - kb
                want[kb:] = np.minimum(orig[kb:], theta + (orig[-1] - theta) * np.arange(n + 1) / n)
            w = np.where(orig > 1e-6, 1 - want / np.maximum(orig, 1e-6), 0.0)
            w[0] = w[-1] = 0.0
            # the extra Thumb1 rotation (thumb_solve.py) at full strength on [ka, kb], ramped at constant speed to 0
            # on the clip's first and last key
            env = np.zeros(len(kt))
            env[ka:kb + 1] = 1.0
            if ka > 0:
                env[:ka] = np.arange(ka) / ka
            if kb < len(kt) - 1:
                env[kb:] = 1 - np.arange(len(kt) - kb) / (len(kt) - 1 - kb)
            dq = deltas.get(side)
            for j in thumbs:
                s = chans[(j, 'rotation')]
                kq = g.accessor(s['output']).astype(float)
                hold_j = kq[(ka + kb) // 2]
                new = np.array([slerp(q, hold_j, wk) for q, wk in zip(kq, w)])
                if dq is not None and j == thumbs[0]:
                    new = np.array([(Rotation.from_quat(q) * Rotation.from_quat(slerp(IDENT, dq, e))).as_quat()
                                    for q, e in zip(new, env)])
                ang = np.degrees(2 * np.arccos(np.clip(np.abs((new * kq).sum(1)), 0, 1)))
                if len(used[s['output']]) > 1:
                    # shared with another clip: give this one its own accessor (set_accessor makes a new view)
                    acc = dict(d['accessors'][s['output']])
                    d['accessors'].append(acc)
                    s['output'] = len(d['accessors']) - 1
                g.set_accessor(s['output'], new.astype(np.float32))
                line = f'{side} {clip:12s} {names[j]:16s} shown {t0:.3f}-{t1:.3f} s, max change {ang.max():5.1f} deg'
                if j == thumbs[0]:
                    sp = lambda a: np.abs(np.diff(a)).max() / np.diff(kt).min()  # noqa: E731
                    line += (f'; off hold (deg) {np.round(orig).astype(int).tolist()} -> '
                             f'{np.round(want).astype(int).tolist()}; peak speed {sp(orig):.0f} -> {sp(want):.0f} deg/s')
                print(line)
    g.save(dst)
    print('WROTE', dst)


if __name__ == '__main__':
    main()
