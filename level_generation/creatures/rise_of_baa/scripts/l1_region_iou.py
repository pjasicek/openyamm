#!/usr/bin/env python3
"""Lane L1, batch 3 V bodies: alpha IoU of a master against its base master inside a band of rows only (the part of
the base the variant keeps), as fractions of the base figure's height from its top.

    l1_region_iou.py <base dir> <master dir> <from fraction> <to fraction> [view ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

base, master, f0, f1 = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
views = sys.argv[5:] or ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
for v in views:
    a = np.asarray(Image.open(base / v).convert("RGBA"))[:, :, 3] > 127
    b = np.asarray(Image.open(master / v).convert("RGBA"))[:, :, 3] > 127
    rows = np.where(a.any(axis=1))[0]
    top, h = rows[0], rows[-1] - rows[0]
    y0, y1 = int(top + f0 * h), int(top + f1 * h)
    sa, sb = a[y0:y1], b[y0:y1]
    iou = (sa & sb).sum() / max(1, (sa | sb).sum())
    print(f"{v}: band {f0:.2f}-{f1:.2f} (rows {y0}-{y1}) IoU {iou:.3f}")
