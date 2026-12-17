#!/usr/bin/env python3
"""Lane L1: the alpha bounding box of the top band of a master (the head with horns and hair), for head crops.

    l1_head_bbox.py <band fraction of the silhouette height> <png>...
"""
import sys

import numpy as np
from PIL import Image

f = float(sys.argv[1])
for p in sys.argv[2:]:
    a = np.asarray(Image.open(p).convert("RGBA"))[:, :, 3] > 127
    rows = np.where(a.any(1))[0]
    y0 = rows[0]
    y1 = int(y0 + f * (rows[-1] - y0))
    cols = np.where(a[y0:y1].any(0))[0]
    print(f"{p.rsplit('/', 1)[-1]}: x {cols[0]}-{cols[-1]} y {y0}-{y1}")
