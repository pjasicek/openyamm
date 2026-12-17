#!/usr/bin/env python3
"""Midline and width of the mesh along its length (Blender frame: forward -Y, up Z): per 5 cm slice of Y, the X
centre and width of the upper body (z over 55 % of height) and of the leg zone (z under 30 %), split left/right.

    midline.py <mesh.glb>
"""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from width_vs_front import glb_points  # noqa: E402

p = glb_points(sys.argv[1])
z0, z1 = p[:, 2].min(), p[:, 2].max()
h = z1 - z0
print(f'height {h:.3f} y {p[:, 1].min():.3f}..{p[:, 1].max():.3f}')
for y in np.arange(p[:, 1].min(), p[:, 1].max(), 0.05):
    s = (p[:, 1] >= y) & (p[:, 1] < y + 0.05)
    up = s & (p[:, 2] > z0 + 0.55 * h)
    lo = s & (p[:, 2] < z0 + 0.30 * h)
    line = f'y {y:+.2f}'
    if up.any():
        x = p[up, 0]
        line += f'  upper centre {(x.min() + x.max()) / 2:+.3f} width {x.max() - x.min():.3f}'
    if lo.any():
        xl = p[lo & (p[:, 0] > 0), 0]
        xr = p[lo & (p[:, 0] < 0), 0]
        if len(xl):
            line += f'  legL x {xl.min():+.3f}..{xl.max():+.3f}'
        if len(xr):
            line += f'  legR x {xr.min():+.3f}..{xr.max():+.3f}'
    print(line)
