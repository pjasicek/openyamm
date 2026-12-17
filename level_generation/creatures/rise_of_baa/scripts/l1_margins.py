#!/usr/bin/env python3
"""Lane L1: print the transparent margins (left, top, right, bottom) of each PNG.

    l1_margins.py <png> ...
"""
import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert("RGBA").getchannel("A")) > 0
    ys, xs = np.where(a)
    h, w = a.shape
    print(f"{p.split('references_hd/')[-1]}: margins l,t,r,b {xs.min()} {ys.min()} {w - 1 - xs.max()} {h - 1 - ys.max()}")
