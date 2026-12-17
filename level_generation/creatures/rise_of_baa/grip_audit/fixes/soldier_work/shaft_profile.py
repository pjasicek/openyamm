#!/usr/bin/env python3
"""Radius profile of shaft props along their common axis (support_hand_rob.py's averaged axis), and where a body's
support hand sits on it per clip frame.
Per prop and 2 cm slab: centre offset from the common line (cm), PCA angle to it (deg), median radius (cm), max radius.
With --body: per frame of --clips (every 1/48 s), the hand's handle-line centre (from --fist's handle_hand_local) as
s on the common axis (m) and its distance to the line (cm).
Usage: shaft_profile.py a.glb,b.glb --socket Xbase [--body b.glb --fist f.json --hand 'Bip01 L Hand' --clips ...]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('props')
ap.add_argument('--socket', default='Xbase')
ap.add_argument('--body')
ap.add_argument('--fist')
ap.add_argument('--hand', default='Bip01 L Hand')
ap.add_argument('--clips', default='Attack,AttackThrust,Attack2')
ap.add_argument('--step', type=float, default=0.02)
a = ap.parse_args()


def unit(v):
    return v / np.linalg.norm(v)


pts, axes = [], []
for p in a.props.split(','):
    g = Glb(p)
    P = g.accessor(g.json['meshes'][g.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION'])
    P = P.astype(float)
    c = P.mean(0)
    u = np.linalg.eigh(np.cov((P - c).T))[1][:, -1]
    if u[np.argmax(np.abs(u))] < 0:
        u = -u
    pts.append(P)
    axes.append((c, u))
c_s = np.mean([x[0] for x in axes], 0)
u_s = unit(np.mean([x[1] for x in axes], 0))
print('common line c', np.round(c_s, 4).tolist(), 'u', np.round(u_s, 4).tolist())
for name, P in zip(a.props.split(','), pts):
    s = (P - c_s) @ u_s
    print(f'== {Path(name).name}: s {s.min():.3f} .. {s.max():.3f} m')
    for s0 in np.arange(np.floor(s.min() / a.step) * a.step, s.max(), a.step):
        sl = P[(s >= s0) & (s < s0 + a.step)]
        if len(sl) < 3:
            continue
        cc = sl.mean(0)
        off = (cc - c_s) - u_s * ((cc - c_s) @ u_s)
        rr = np.linalg.norm((sl - cc) - np.outer((sl - cc) @ u_s, u_s), axis=1)
        print(f'  s {s0:+.2f} n {len(sl):4d} off {np.linalg.norm(off) * 100:5.2f} R med {np.median(rr) * 100:5.2f} '
              f'max {rr.max() * 100:5.2f}')
if a.body:
    g = Glb(a.body)
    m = Model(g)
    names = [n.get('name') for n in g.json['nodes']]
    ni = {n: i for i, n in enumerate(names)}
    Ch = np.asarray(json.loads(Path(a.fist).read_text())['handle_hand_local']['C'], float)
    for clip in a.clips.split(','):
        tm = max(m.clip_times(clip)) if hasattr(m, 'clip_times') else 1.0
        print(f'== {clip}')
        line = []
        for t in np.arange(0, tm + 1e-6, 1 / 48):
            W = m.world(m.sample(clip, float(t)))
            S, H = W[ni[a.socket]], W[ni[a.hand]]
            cp = H[:3, :3] @ Ch + H[:3, 3]
            loc = np.linalg.solve(S[:3, :3], cp - S[:3, 3])
            s = (loc - c_s) @ u_s
            d = np.linalg.norm((loc - c_s) - u_s * s) * np.linalg.norm(S[:3, 0])
            line.append(f'{t:.3f}:{s:+.2f}/{d * 100:.0f}')
        print('  ' + ' '.join(line))
