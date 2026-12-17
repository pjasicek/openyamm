"""Per-band outline distances (p95 and max of master-only and base-only pixels) for one master set.

Bands are fractions of the base figure's height. usage: bands.py <base dir> <tier dir>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

V = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
BANDS = [("head", 0.0, 0.15), ("shoulders", 0.15, 0.35), ("waist", 0.35, 0.6), ("lower", 0.6, 0.88),
         ("feet", 0.88, 1.01)]
base, d = Path(sys.argv[1]), Path(sys.argv[2])
for v in V:
    m = np.asarray(Image.open(d / v).convert("RGBA"))[..., 3] >= 128
    b = np.asarray(Image.open(base / v).convert("RGBA"))[..., 3] >= 128
    do = ndimage.distance_transform_edt(~b)
    di = ndimage.distance_transform_edt(b)
    ys = np.nonzero(b.any(axis=1))[0]
    y0, h = ys[0], ys[-1] - ys[0]
    out = []
    for name, f0, f1 in BANDS:
        r0, r1 = int(y0 + f0 * h), int(y0 + f1 * h)
        mo = (m & ~b)[r0:r1]
        bo = (b & ~m)[r0:r1]
        o = do[r0:r1][mo]
        i = di[r0:r1][bo]
        out.append(f"{name} out {np.percentile(o, 95) if o.size else 0:.0f}/{o.max() if o.size else 0:.0f} "
                   f"in {np.percentile(i, 95) if i.size else 0:.0f}/{i.max() if i.size else 0:.0f}")
    print(v[:2], " | ".join(out))
