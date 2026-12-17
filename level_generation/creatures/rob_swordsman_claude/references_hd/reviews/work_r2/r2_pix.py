"""Reviewer 2: print RGBA of a pixel box (args: image x0 y0 x1 y1 step)."""
import sys

import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert('RGBA'))
x0, y0, x1, y1, st = (int(v) for v in sys.argv[2:7])
for y in range(y0, y1, st):
    print(y, ' '.join('%02x%02x%02x/%d' % (*a[y, x, :3], a[y, x, 3]) for x in range(x0, x1, st)))
