#!/usr/bin/env python3
"""Lane L1: find enclosed pixels with alpha below a threshold (default 250) that are not connected to the canvas
border: semi-transparent holes that alpha_holes.py (alpha < 128) does not count.

    l1_soft_holes.py <png> ... [--below 250]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

args = sys.argv[1:]
below = 250
if "--below" in args:
    i = args.index("--below")
    below = int(args[i + 1])
    args = args[:i] + args[i + 2:]
for p in args:
    a = np.array(Image.open(p).convert("RGBA"))[..., 3]
    clear = a < below
    lab, n = ndimage.label(clear)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    print(p.split("references_hd/")[-1])
    for i in range(1, n + 1):
        if i in border:
            continue
        ys, xs = np.where(lab == i)
        if len(ys) >= 50:
            print(f"  {len(ys)} px at x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()} alpha min {a[ys, xs].min()} "
                  f"mean {a[ys, xs].mean():.0f}")
