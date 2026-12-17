#!/usr/bin/env python3
"""Lane M2: print RGB values on a grid around a point (for picking colour thresholds).

    m2_px_grid.py <png> <cx> <cy> <half> <step>
"""
import sys

import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))
cx, cy, half, step = (int(v) for v in sys.argv[2:6])
for y in range(cy - half, cy + half + 1, step):
    row = []
    for x in range(cx - half, cx + half + 1, step):
        r, g, b, al = a[y, x]
        row.append(f"{r:3d},{g:3d},{b:3d}")
    print(f"y{y}: " + " | ".join(row))
