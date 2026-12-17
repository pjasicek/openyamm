#!/usr/bin/env python3
"""Lane L6 (crossbowman): ease one digit out of the held prop in chosen clips, so grip_audit_gate.py's sink passes,
with smooth key corrections.

In the crossbowman's Death and Dead the thumb's own keys are constant, but its skin carries 5-9 % ForearmTwist weight:
as the wrist bends (up to 119 deg in Death) the thumb skin is dragged 0.9-1.1 cm into the bow. The correction is a
rotation of the digit's root joint about a fixed hand-local axis through the joint, applied before its own local
rotation (q' = R(theta) q), theta per frame the smallest that brings that digit's sink (the gate's measure,
l6_audit_measure.py) to --target cm. The axis and its sign are chosen once at the worst frame among: the handle axis,
and the normal to the handle axis and the digit's root->tip direction (whichever needs the smallest angle).
Per clip: theta solved at the gate's 48 fps frames; each key of the hand's rotation channel takes the largest theta
of its two neighbouring intervals; spread (max over +-2 keys, then a Gaussian of sigma 1.5 keys, never below the
solve); the digit root's rotation channel in that clip is then re-keyed on the hand's key times (its sampler input
is the hand's). The digit's keys must be constant in that clip (else exit 1).
Writes a fix JSON for l6_key_fix_apply.py: {"channels": {clip: {joint: {"path": "rotation", "input_of": hand,
"values": [...], "expect_values": [the constant key]}}}, "report": {...}}.
Usage: l6_digit_ease.py <body glb> <side> <prop glb> <node> <digit root joint> <clips A,B> <out json>
       [--target 0.7] [--max-deg 45]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l6_audit_measure import AuditMeasure, finger_of  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('side')
ap.add_argument('prop')
ap.add_argument('node')
ap.add_argument('joint')
ap.add_argument('clips')
ap.add_argument('out')
ap.add_argument('--target', type=float, default=0.7)
ap.add_argument('--max-deg', type=float, default=45.0)
a = ap.parse_args()
am = AuditMeasure(a.body, a.side, a.prop, a.node)
m, g = am.m, am.g
ni = am.ni
jr = ni[a.joint]
hand = am.hand
digit = finger_of(a.joint)


def rot(axis, deg):
    th = np.radians(deg) / 2
    return np.r_[axis * np.sin(th), np.cos(th)]


def qmul(p, q):
    x1, y1, z1, w1 = p
    x2, y2, z2, w2 = q
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def sink_at(clip, t, axis_h, deg):
    loc = m.sample(clip, t)
    tr, q, sc = loc.get(jr, m.rest[jr])
    loc[jr] = [tr, qmul(rot(axis_h, deg), q), sc]
    r = am.frame(m.world(loc))
    return r['sink_by'][digit], r


def channel(an, node, path):
    for ch in an['channels']:
        if ch['target']['node'] == node and ch['target']['path'] == path:
            return ch
    return None


anims = {an['name']: an for an in g.json['animations']}
clips = a.clips.split(',')
# frames and the worst one
frames = {}
worst = (0.0, None, None)
for clip in clips:
    dur = m.clip_times(clip)[-1]
    nfr = max(2, int(round(dur * 48)) + 1)
    frames[clip] = np.linspace(0.0, dur, nfr)
    for t in frames[clip]:
        sk, _ = sink_at(clip, float(t), np.array([1.0, 0, 0]), 0.0)
        if sk > worst[0]:
            worst = (sk, clip, float(t))
print(f'worst {digit} sink {worst[0]:.2f} cm at {worst[1]} {worst[2]:.3f}', flush=True)
# axis candidates (hand-local), at the worst frame
Ww = m.world(m.sample(worst[1], worst[2]))
r0 = am.frame(Ww)
Hr = Ww[hand][:3, :3]
u = r0['u']
tip = Ww[am.chains[digit][-1]][:3, 3] - Ww[jr][:3, 3]
cands = []
for nm, axw in (('handle axis', u), ('lift', np.cross(u, tip / np.linalg.norm(tip)))):
    axw = axw / np.linalg.norm(axw)
    axh = Hr.T @ axw
    for sgn in (1.0, -1.0):
        need = None
        for deg in np.arange(1.0, a.max_deg + 0.1, 1.0):
            if sink_at(worst[1], worst[2], axh * sgn, deg)[0] <= a.target:
                need = deg
                break
        print(f'  axis {nm} sign {sgn:+.0f}: {need} deg', flush=True)
        if need is not None:
            cands.append((need, nm, axh * sgn))
if not cands:
    raise SystemExit('no axis clears the digit within --max-deg')
need, axis_name, axis_h = min(cands, key=lambda c: c[0])
print(f'axis: {axis_name}, hand-local {axis_h.round(4).tolist()}', flush=True)

fix = {'about': f'l6_digit_ease.py: {a.joint} eased out of the prop in {a.clips} (sink target {a.target} cm)',
       'channels': {}, 'report': {'axis': axis_name, 'axis_hand_local': axis_h.tolist(), 'clips': {}}}
for clip in clips:
    an = anims[clip]
    chd = channel(an, jr, 'rotation')
    qd = g.accessor(an['samplers'][chd['sampler']]['output']).astype(float)
    if np.abs(qd - qd[0]).max() > 1e-6:
        raise SystemExit(f'{clip}: {a.joint} keys are not constant')
    chh = channel(an, hand, 'rotation')
    kt = g.accessor(an['samplers'][chh['sampler']]['input']).astype(float).ravel()
    ft = frames[clip]
    # theta per 48 fps frame (bisection on 0.25 deg)
    th = np.zeros(len(ft))
    for i, t in enumerate(ft):
        if sink_at(clip, float(t), axis_h, 0.0)[0] <= a.target:
            continue
        lo, hi = 0.0, a.max_deg
        if sink_at(clip, float(t), axis_h, hi)[0] > a.target:
            raise SystemExit(f'{clip} {t:.3f}: {a.max_deg} deg is not enough')
        while hi - lo > 0.25:
            mid = (lo + hi) / 2
            if sink_at(clip, float(t), axis_h, mid)[0] <= a.target:
                hi = mid
            else:
                lo = mid
        th[i] = hi
    # keys: the largest theta in the two neighbouring intervals; spread; never below the solve
    kth = np.array([th[(ft >= kt[max(k - 1, 0)] - 1e-9) & (ft <= kt[min(k + 1, len(kt) - 1)] + 1e-9)].max(initial=0.0)
                    for k in range(len(kt))])
    if len(kt) > 2:
        sm = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(kth, 5, mode='nearest'), 1.5, mode='nearest')
        kth = np.maximum(sm, kth)
    else:
        kth[:] = kth.max()
    vals = [qmul(rot(axis_h, float(d)), qd[0]) for d in kth]
    vals = [v / np.linalg.norm(v) for v in vals]
    fix['channels'][clip] = {a.joint: {'path': 'rotation', 'input_of': am.names[hand],
                                       'values': [v.tolist() for v in vals], 'expect_values': [qd[0].tolist()]}}
    fix['report']['clips'][clip] = {'keys': len(kt), 'max_deg': round(float(kth.max()), 2),
                                    'frames_solved': int((th > 0).sum()), 'frames': len(ft)}
    print(clip, fix['report']['clips'][clip], flush=True)
Path(a.out).write_text(json.dumps(fix, indent=1) + '\n')
print('WROTE', a.out)
