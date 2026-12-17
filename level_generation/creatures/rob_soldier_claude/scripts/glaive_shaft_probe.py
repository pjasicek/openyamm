"""Colour along the glaive master's shaft axis: runs of similar colour (butt cap, pale shaft, rings, collar, socket).

Usage: glaive_shaft_probe.py <01_profile_full.png> <axis a> <axis b>"""
import sys

import numpy as np
from PIL import Image

im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
A, B = float(sys.argv[2]), float(sys.argv[3])
fg = np.abs(im - 128).max(2) >= 10
cols = np.flatnonzero(fg.any(0))
x0, x1 = cols.min(), cols.max()
prev, start = None, x0
for x in range(x0, x1 + 2):
    if x <= x1:
        y = int(round(A + B * x))
        c = im[y - 3:y + 4, x].mean(0)
        lum = c.mean()
        cls = ('yellowgreen' if c[1] - c[2] > 35 else 'dark' if lum < 90 else 'pale' if lum > 140 else 'mid')
    else:
        cls = None
    if cls != prev:
        if prev is not None:
            print(f'{prev:12s} x {start}-{x - 1} ({(start - x0) / (x1 - x0):.3f}-{(x - 1 - x0) / (x1 - x0):.3f} L)')
        prev, start = cls, x
print('x0', x0, 'x1', x1)
