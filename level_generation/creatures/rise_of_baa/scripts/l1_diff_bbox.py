#!/usr/bin/env python3
"""Lane L1: bounding box and pixel count of the RGBA difference (any channel > 8) between two PNGs.

    l1_diff_bbox.py a.png b.png
"""
import sys

import numpy as np
from PIL import Image

a = np.array(Image.open(sys.argv[1]).convert("RGBA")).astype(int)
b = np.array(Image.open(sys.argv[2]).convert("RGBA")).astype(int)
d = (np.abs(a - b) > 8).any(-1)
ys, xs = np.nonzero(d)
print(f"{int(d.sum())} px" + (f", bbox {xs.min()},{ys.min()},{xs.max() + 1},{ys.max() + 1}" if d.any() else ""))
