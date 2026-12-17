#!/usr/bin/env python3
"""Lane M2: count a master's partly visible pixels (alpha 1-254) and visible pixels outside the base master's
silhouette (base alpha < 128, grown by 3 px), and print the bounding box of the outside ones.

    m2_stray.py <base view png> <master png> [...]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

base = np.array(Image.open(sys.argv[1]).convert("RGBA"))[:, :, 3] >= 128
grown = ndimage.binary_dilation(base, iterations=3)
for p in sys.argv[2:]:
    a = np.array(Image.open(p).convert("RGBA"))[:, :, 3]
    if a.shape != base.shape:
        print(f"{p}: size {a.shape} != base {base.shape}")
        continue
    semi = int(((a > 0) & (a < 255)).sum())
    out = (a > 0) & ~grown
    n = int(out.sum())
    box = ""
    if n:
        ys, xs = np.nonzero(out)
        box = f" box x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}, max alpha {int(a[out].max())}"
    print(f"{p}: semi-alpha {semi}, visible outside base {n}{box}")
