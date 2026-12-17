#!/usr/bin/env python3
"""Lane L1 helper: per row, the x runs of a pixel class inside a box, to register thin parts (hair locks) between
two images. Classes: cap (flat-render cream), hair (blond: r-g <= 40, smoothed luminance > 115), skin (r-g > 40).

    python3 l1_row_runs.py <png> <class> <x0> <x1> <y0> <y1> [<step>]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

im = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.float32)
cls = sys.argv[2]
x0, x1, y0, y1 = (int(v) for v in sys.argv[3:7])
step = int(sys.argv[7]) if len(sys.argv) > 7 else 50
a = im[..., 3] > 127
r, g = im[..., 0], im[..., 1]
if cls == "cap":
    m = a & (np.abs(im[..., :3] - np.array([229.0, 210.0, 175.0])).max(-1) < 20)
elif cls == "hair":
    m = a & (r - g <= 40) & (ndimage.gaussian_filter(im[..., :3].mean(-1), 3) > 115)
    m = ndimage.binary_opening(m, iterations=2)
else:
    m = a & (r - g > 40) & (r > 150)
for y in range(y0, y1 + 1, step):
    row = m[y, x0:x1]
    runs = []
    start = None
    for i, v in enumerate(np.append(row, False)):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= 4:
                runs.append(f"{x0 + start}-{x0 + i - 1}")
            start = None
    print(y, " ".join(runs))
