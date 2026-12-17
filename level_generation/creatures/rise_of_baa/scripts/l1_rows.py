"""Lane L1: per-PNG alpha landmarks for the band warp: sole (last row with >= 10 opaque px), hem (lowest row whose
opaque extent is over 1.6x the median extent of the 40 rows above the sole) and the opaque extent (x0-x1) at the
given rows.
    l1_rows.py "y,y,..." a.png b.png ...
"""
import sys

import numpy as np
from PIL import Image

rows = [int(v) for v in sys.argv[1].split(",")] if sys.argv[1] else []
for f in sys.argv[2:]:
    a = np.array(Image.open(f).convert("RGBA"))[..., 3] > 128
    cnt = a.sum(axis=1)
    sole = int(np.nonzero(cnt >= 10)[0].max())

    def ext(y):
        xs = np.nonzero(a[y])[0]
        return (int(xs.min()), int(xs.max())) if len(xs) else (0, 0)

    feet = np.median([ext(y)[1] - ext(y)[0] for y in range(sole - 50, sole - 10)])
    hem = sole
    for y in range(sole, sole - 500, -1):
        e = ext(y)
        if e[1] - e[0] > 1.6 * feet:
            hem = y
            break
    print(f.split("references_hd/")[-1], "sole", sole, "hem", hem, "feet", int(feet), "hem extent", ext(hem),
          {y: ext(y) for y in rows})
