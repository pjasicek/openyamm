#!/usr/bin/env python3
"""Spear against the body, per clip at 48 fps: body vertices off the right arm inside the shaft (a cylinder of the
shaft's radius around the prop's long axis, its whole length; the blade counts as shaft), the deepest one (cm) and the
frames with one deeper than 1 cm. Usage: spear_body.py <body glb> <prop glb> [--clips A,B]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('prop')
ap.add_argument('--clips', default='')
o = ap.parse_args()
g = Glb(Path(o.glb))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
sock = names.index('Spear')
pm = Model(Glb(Path(o.prop)))
prop = np.concatenate([p for p, _ in pm.skinned_positions(pm.world({}))])
AX = int(np.argmax(prop.max(0) - prop.min(0)))
others = [k for k in range(3) if k != AX]
mid = (prop.max(0) + prop.min(0)) / 2
shaft = (prop[:, AX] > prop[:, AX].min() + 0.3) & (prop[:, AX] < prop[:, AX].min() + 0.9)
R = float(np.percentile(np.linalg.norm(prop[shaft][:, others] - mid[others], axis=1), 95))
a0 = mid.copy(); a0[AX] = prop[:, AX].min()
a1 = mid.copy(); a1[AX] = prop[:, AX].max()
dom = []
for pr in m.primitives[:2]:
    dom.append(np.array([m.joints[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
dom = np.concatenate(dom)
off_arm = ~np.array([' R ' in names[j] and any(k in names[j] for k in ('Hand', 'Finger', 'Forearm', 'UpperArm', 'Xhalf'))
                     for j in dom])
print(f'shaft radius {100 * R:.2f} cm, length {prop[:, AX].max() - prop[:, AX].min():.3f} m')
for clip in [c for c in m.clips if not o.clips or c in o.clips.split(',')]:
    dur = max(m.clip_times(clip))
    worst, worst_t, bad = 0.0, 0.0, 0
    for t in np.arange(0, dur + 1e-9, 1 / 48):
        w = m.world(m.sample(clip, t))
        body = np.concatenate([p for p, _ in m.skinned_positions(w)[:2]])[off_arm]
        W = w[sock]
        p0 = (W @ np.r_[a0, 1])[:3]
        p1 = (W @ np.r_[a1, 1])[:3]
        d = p1 - p0
        s = np.clip((body - p0) @ d / (d @ d), 0, 1)
        dist = np.linalg.norm(body - (p0 + s[:, None] * d), axis=1)
        depth = float(max(0.0, R - dist.min()))
        if depth > worst:
            worst, worst_t = depth, t
        bad += depth > 0.01
    print(f'{clip:14s} deepest body vertex in the shaft {100 * worst:5.2f} cm at {worst_t:.3f} s, frames > 1 cm {bad}')
