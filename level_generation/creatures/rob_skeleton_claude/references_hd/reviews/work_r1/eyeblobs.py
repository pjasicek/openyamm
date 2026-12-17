#!/usr/bin/env python3
"""eyeblobs.py <img> <mode dark|bright> <thr> x0,y0,x1,y1 ...: centroid and bbox of the largest dark/bright blob."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

im = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32)
lum = im @ np.array([0.299, 0.587, 0.114], np.float32)
mode, thr = sys.argv[2], float(sys.argv[3])
for arg in sys.argv[4:]:
    x0, y0, x1, y1 = (int(v) for v in arg.split(","))
    sub = lum[y0:y1, x0:x1]
    m = sub < thr if mode == "dark" else sub > thr
    lab, n = ndimage.label(m)
    if not n:
        print(f"  {arg}: none")
        continue
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    ys, xs = np.where(lab == k)
    print(f"  {arg}: centroid ({xs.mean() + x0:.0f}, {ys.mean() + y0:.0f}) bbox x {xs.min() + x0}-{xs.max() + x0} "
          f"y {ys.min() + y0}-{ys.max() + y0} n {len(xs)}")
