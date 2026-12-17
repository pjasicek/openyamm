#!/usr/bin/env python3
"""Radius profile of a held prop along its handle axis (LOD0 mesh of the prop GLB, in its node space = the socket's
space): the handle axis is the principal axis of the vertices within <near> m of the origin. Prints per 1 cm slab the
axial position, vertex count, median and max radius off the axis.
Usage: prop_profile.py <prop glb> [near m]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

h = Glb(sys.argv[1])
near_r = float(sys.argv[2]) if len(sys.argv) > 2 else 0.15
P = h.accessor(h.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
near = P[np.linalg.norm(P, axis=1) < near_r]
c = near.mean(0)
u = np.linalg.eigh(np.cov((near - c).T))[1][:, -1]
if u[1] < 0:
    u = -u
s = (P - c) @ u
r = np.linalg.norm((P - c) - np.outer(s, u), axis=1)
print('centre', c.round(4), 'axis', u.round(4))
for a in np.arange(np.floor(s.min() * 100) / 100, s.max(), 0.01):
    k = (s >= a) & (s < a + 0.01)
    if k.any():
        print(f'{a:+.2f} n {int(k.sum()):3d} r_med {np.median(r[k]) * 100:5.2f} cm r_max {r[k].max() * 100:5.2f} cm')
