"""Pixels the base covers but the master leaves empty (and the reverse) inside a box, per row band.

usage: python3 region_diff.py <master.png> <base.png> x0 y0 x1 y1
"""
import sys
import numpy as np
from PIL import Image

m = np.asarray(Image.open(sys.argv[1]).convert('RGBA'))[..., 3] > 128
b = np.asarray(Image.open(sys.argv[2]).convert('RGBA'))[..., 3] > 128
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
mm = m[y0:y1, x0:x1]
bb = b[y0:y1, x0:x1]
print(sys.argv[1].split('/creatures/')[-1], 'base-only', int((bb & ~mm).sum()), 'master-only', int((mm & ~bb).sum()))
for y in range(0, y1 - y0, 8):
    rowB = bb[y]
    rowM = mm[y]
    xb = np.nonzero(rowB)[0]
    xm = np.nonzero(rowM)[0]
    sb = f"{xb.min() + x0}-{xb.max() + x0}" if xb.size else '-'
    sm = f"{xm.min() + x0}-{xm.max() + x0}" if xm.size else '-'
    print(f"  y {y + y0}: base {sb} master {sm} base-only {int((rowB & ~rowM).sum())}")
