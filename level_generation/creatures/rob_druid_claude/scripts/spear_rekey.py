"""The base druid's Spear hangs under B_Pelvis and is keyed to follow the left hand only at its own keys (43 in
Attack, 16 in Hit): between keys the pelvis-space interpolation drifts off the hand by up to 1 cm, into the fingers.
This rekeys the Spear node of every clip at FPS (plus the clip's end): where the spear is held (its pose in the hand
frame within --held-tol of the reference pose's, Standing at 0 s), it is the hand's world pose times that reference
grip, exactly; where it has left the hand (the drop in Death, Dead) it keeps the clip's own sampled pose; between,
a smoothed weight blends the two (position lerp, rotation slerp). Scale keys are left as they are.
Also writes <out>.held.json: per clip the key times and weights (fist_solve_side.py reads the weights from the
rekeyed socket the same way).
Usage: spear_rekey.py <in glb> <out glb> [--socket Spear] [--hand B_L_Hand] [--fps 48] [--release-step m]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model, matrix_quaternion  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--socket', default='Spear')
ap.add_argument('--hand', default='B_L_Hand')
ap.add_argument('--fps', type=float, default=48.0)
ap.add_argument('--ref-clip', default='Standing')
ap.add_argument('--held-tol', type=float, default=0.01)
ap.add_argument('--held-ramp', type=float, default=0.05)
ap.add_argument('--smooth', type=int, default=3)
ap.add_argument('--release-step', type=float, default=0.0,
                help='m: in Death/Dead clips the spear stays exactly in the hand until the first key whose own shaft '
                     'axis is this far from the grip point (the point of the held axis nearest the finger roots; needs '
                     '--prop), and takes its own pose from that key on (a step: no half-held frames where the shaft '
                     'drifts through a closed fist); 0 = the smoothed blend')
ap.add_argument('--prop', help='the prop GLB (its LOD0 vertices give the shaft axis for --release-step)')
a = ap.parse_args()

g = Glb(Path(a.src))
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
si, hi = names.index(a.socket), names.index(a.hand)
parent = m.parent[si]
W0 = m.world(m.sample(a.ref_clip, 0.0))
L_ref = np.linalg.inv(W0[hi]) @ W0[si]
if a.release_step > 0:
    pg = Glb(Path(a.prop))
    PV = pg.accessor(pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION'])
    PV = PV.astype(np.float64)
    c0 = PV.mean(0)
    u0 = np.linalg.eigh(np.cov((PV - c0).T))[1][:, -1]
    side = a.hand.split('_')[1]
    roots = [names.index(f'B_{side}_Finger{k}') for k in (1, 2, 3, 4)]
    kn = (np.linalg.inv(W0[hi]) @ np.r_[np.mean([W0[r][:3, 3] for r in roots], 0), 1.0])[:3]
    ch, uh = (L_ref @ np.r_[c0, 1.0])[:3], L_ref[:3, :3] @ u0
    uh = uh / np.linalg.norm(uh)
    GRIP = ch + uh * ((kn - ch) @ uh)        # hand-local grip point on the held axis


def axis_dist(L):
    c, u = (L @ np.r_[c0, 1.0])[:3], L[:3, :3] @ u0
    u = u / np.linalg.norm(u)
    v = GRIP - c
    return float(np.linalg.norm(v - u * (v @ u)))


def unscaled(M):
    R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0, keepdims=True)
    return R


def slerp(q0, q1, t):
    if q0 @ q1 < 0:
        q1 = -q1
    d = float(np.clip(q0 @ q1, -1, 1))
    if d > 0.9995:
        q = q0 + t * (q1 - q0)
    else:
        th = np.arccos(d)
        q = (np.sin((1 - t) * th) * q0 + np.sin(t * th) * q1) / np.sin(th)
    return q / np.linalg.norm(q)


report = {}
for clip, ai in m.clips.items():
    an = doc['animations'][ai]
    ch = {c['target']['path']: c for c in an['channels'] if c['target']['node'] == si}
    if 'translation' not in ch or 'rotation' not in ch:
        print(clip, 'no spear keys: skipped')
        continue
    times = m.clip_times(clip)
    end = times[-1]
    T = np.unique(np.r_[np.arange(0.0, end, 1.0 / a.fps), end])
    dev, held_t, held_q, own_t, own_q, adist = [], [], [], [], [], []
    for t in T:
        w = m.world(m.sample(clip, float(t)))
        L = np.linalg.inv(w[hi]) @ w[si]
        dev.append(float(np.linalg.norm(L[:3, 3] - L_ref[:3, 3])))
        if a.release_step > 0:
            adist.append(axis_dist(L))
        Pinv = np.linalg.inv(w[parent])
        Sh = Pinv @ (w[hi] @ L_ref)            # held: the reference grip in the hand, in the parent's space
        So = Pinv @ w[si]                      # the clip's own pose
        held_t.append(Sh[:3, 3])
        own_t.append(So[:3, 3])
        held_q.append(matrix_quaternion(unscaled(Sh)))
        own_q.append(matrix_quaternion(unscaled(So)))
    wt = np.clip(1 - (np.array(dev) - a.held_tol) / a.held_ramp, 0, 1)
    dying = any(w_ in clip.lower() for w_ in ('death', 'dead', 'die'))
    if a.release_step > 0 and dying:
        off = np.nonzero(np.array(adist) > a.release_step)[0]
        wt = np.ones(len(T))
        if len(off):
            wt[off[0]:] = 0.0
            print(clip, 'released at key', int(off[0]), 'time', round(float(T[off[0]]), 4), 'axis off the grip cm',
                  round(adist[off[0]] * 100, 2), 'before', round(adist[max(off[0] - 1, 0)] * 100, 2))
    elif a.smooth > 0 and len(wt) > 1 and wt.min() < 1:
        k = a.smooth
        pad = np.r_[np.repeat(wt[0], k), wt, np.repeat(wt[-1], k)]
        wt = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), mode='valid')
    tr = np.array([wt[k] * held_t[k] + (1 - wt[k]) * own_t[k] for k in range(len(T))])
    qs = np.array([slerp(own_q[k], held_q[k], float(wt[k])) for k in range(len(T))])
    tin = g.append_accessor(T[:, None], 'SCALAR')
    for path, vals, kind in (('translation', tr, 'VEC3'), ('rotation', qs, 'VEC4')):
        an['samplers'].append({'input': tin, 'output': g.append_accessor(vals, kind), 'interpolation': 'LINEAR'})
        ch[path]['sampler'] = len(an['samplers']) - 1
    report[clip] = {'keys': len(T), 'held_min': round(float(wt.min()), 3), 'held_max': round(float(wt.max()), 3),
                    'drift_before_mm': round(float(max(d for d, x in zip(dev, wt) if x > 0.99) * 1000), 2)
                    if (wt > 0.99).any() else None,
                    'times': [round(float(x), 5) for x in T], 'weights': [round(float(x), 4) for x in wt]}
    print(clip, {k: v for k, v in report[clip].items() if k not in ('times', 'weights')}, flush=True)
g.write(a.out)
Path(a.out + '.held.json').write_text(json.dumps(report))
print('WROTE', a.out)
