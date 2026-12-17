"""Row extents of a native Maestro frame's alpha (to read shoulder width, crown and navel heights in pixels).
Usage: maestro_rows.py <png> <x0> <x1> <y0> <y1> [step]"""
import sys

import numpy as np
from PIL import Image

png, x0, x1, y0, y1 = sys.argv[1], *map(int, sys.argv[2:6])
step = int(sys.argv[6]) if len(sys.argv) > 6 else 2
a = np.asarray(Image.open(png).convert('RGBA'))[..., 3] > 16
for y in range(y0, y1, step):
    xs = np.nonzero(a[y, x0:x1])[0]
    if len(xs):
        runs = np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1)
        print(y, ' '.join(f'{r[0] + x0}-{r[-1] + x0}' for r in runs))
    else:
        print(y, '-')
