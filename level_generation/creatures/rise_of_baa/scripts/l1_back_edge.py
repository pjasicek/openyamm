#!/usr/bin/env python3
"""Lane L1: left-most alpha x per row of two images (the second shifted by dx, dy), to place a seam where two hair
outlines agree.

    l1_back_edge.py <a.png> <b.png> <dx> <dy> <y0> <y1> [--mirror-b]
"""
import sys

import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))[..., 3] > 127
bi = Image.open(sys.argv[2]).convert("RGBA")
if "--mirror-b" in sys.argv:
    bi = bi.transpose(Image.FLIP_LEFT_RIGHT)
b = np.asarray(bi)[..., 3] > 127
dx, dy, y0, y1 = (int(v) for v in sys.argv[3:7])
for y in range(y0, y1, 5):
    xa = np.where(a[y])[0]
    xb = np.where(b[y - dy])[0]
    print(y, xa[0] if len(xa) else None, (xb[0] + dx) if len(xb) else None)
