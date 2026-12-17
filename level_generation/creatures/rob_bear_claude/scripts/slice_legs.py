#!/usr/bin/env python3
"""Leg centrelines and body profile of the cleaned bear (Blender frame: forward -Y, up Z, left +X).

Per leg box (front y < 0, hind y > 0, side by sign of x), every 2 cm of height up to 40 cm: centroid (x, y) and the
y extent of the slice. Per 5 cm of y: top and bottom z near the midline (|x| < 4 cm) - the spine and belly profile.

    slice_legs.py <mesh.glb>
"""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from width_vs_front import glb_points  # noqa: E402

p = glb_points(sys.argv[1])
p[:, 2] -= p[:, 2].min()
boxes = {'FL': (1, -0.40, -0.02), 'FR': (-1, -0.40, -0.02), 'HL': (1, 0.08, 0.50), 'HR': (-1, 0.08, 0.50)}
for name, (s, y0, y1) in boxes.items():
    print('LEG', name)
    for z in np.arange(0.0, 0.42, 0.02):
        sel = (p[:, 2] >= z) & (p[:, 2] < z + 0.02) & (p[:, 1] > y0) & (p[:, 1] < y1) & (s * p[:, 0] > 0.04)
        if sel.sum() < 3:
            continue
        q = p[sel]
        print(f'  z {z:.2f} n {sel.sum():4d} cx {q[:, 0].mean():+.3f} cy {q[:, 1].mean():+.3f} '
              f'x {q[:, 0].min():+.3f}..{q[:, 0].max():+.3f} y {q[:, 1].min():+.3f}..{q[:, 1].max():+.3f}')
print('PROFILE (|x| < 0.04)')
for y in np.arange(p[:, 1].min(), p[:, 1].max(), 0.05):
    sel = (np.abs(p[:, 0]) < 0.04) & (p[:, 1] >= y) & (p[:, 1] < y + 0.05)
    if sel.sum():
        print(f'  y {y:+.2f} top {p[sel, 2].max():.3f} bottom {p[sel, 2].min():.3f}')
