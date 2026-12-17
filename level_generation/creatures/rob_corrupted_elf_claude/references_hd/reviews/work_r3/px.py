"""px.py <img> x0 y0 x1 y1: print RGBA of a small window (step 2)."""
import sys

import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
for y in range(y0, y1, 3):
    print(y, " ".join(f"{a[y, x, 0]:3d},{a[y, x, 3]:3d}" for x in range(x0, x1, 3)))
