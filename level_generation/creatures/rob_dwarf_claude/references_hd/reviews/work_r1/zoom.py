#!/usr/bin/env python3
"""zoom.py <master.png> <base.png> <x0> <y0> <x1> <y1> <out.png> [scale]: master on grey, base outline red."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

m = np.array(Image.open(sys.argv[1]).convert("RGBA"))
b = np.array(Image.open(sys.argv[2]).convert("RGBA"))[..., 3] >= 128
x0, y0, x1, y1 = map(int, sys.argv[3:7])
sc = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
al = m[..., 3:4] / 255.0
out = (m[..., :3] * al + np.array([120, 120, 120]) * (1 - al)).astype(np.uint8)
edge = b & ~ndimage.binary_erosion(b, iterations=2)
out[edge] = (255, 0, 0)
mm = m[..., 3] >= 128
medge = mm & ~ndimage.binary_erosion(mm, iterations=1)
out[medge & ~edge] = (0, 255, 255)
im = Image.fromarray(out[y0:y1, x0:x1])
if sc != 1.0:
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
im.save(sys.argv[7])
