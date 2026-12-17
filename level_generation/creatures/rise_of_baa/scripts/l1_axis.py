"""Mean horizontal centre ((left + right) / 2 of alpha >= 128) of a view over a band of rows, and its spread.

Usage: l1_axis.py y0 y1 png...
"""
import sys

import numpy as np
from PIL import Image

y0, y1 = int(sys.argv[1]), int(sys.argv[2])
for path in sys.argv[3:]:
    m = np.asarray(Image.open(path).convert("RGBA"))[..., 3] >= 128
    centres = []
    for y in range(y0, y1):
        xs = np.where(m[y])[0]
        if len(xs):
            centres.append((xs[0] + xs[-1]) / 2)
    c = np.array(centres)
    print(f"{'/'.join(path.split('/')[-2:])}: centre mean {c.mean():.1f} median {np.median(c):.1f} "
          f"min {c.min():.1f} max {c.max():.1f} over {len(c)} rows")
