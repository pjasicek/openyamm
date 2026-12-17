#!/usr/bin/env python3
"""Lane M1 (T2R, 2026-12-12): a head crop box for m1_head_prep.py from a front master's alpha: from the figure's top
row down <depth> px, the alpha's column span in the lower half of that band (below a topknot or spike), widened to a
square with a margin.

    m1_head_box.py <01_front.png> <depth px> [margin px]
"""
import sys

import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))[:, :, 3] > 128
depth = int(sys.argv[2])
margin = int(sys.argv[3]) if len(sys.argv) > 3 else 20
rows = np.where(a.any(axis=1))[0]
top = int(rows[0])
band = a[top + depth // 2: top + depth]
cols = np.where(band.any(axis=0))[0]
x0, x1 = int(cols[0]), int(cols[-1])
cx = (x0 + x1) // 2
half = max((x1 - x0) // 2, depth // 2) + margin
y0 = max(top - margin, 0)
print(f"{cx - half},{y0},{cx + half},{y0 + 2 * half}")
