#!/usr/bin/env python3
"""Lane L1 helper: list the big dark components of a PNG (smoothed luminance under a threshold, closed 3 px), with
area, bounding box and centre, to tune garment detection.

    python3 l1_dark_components.py <png> <thr> [min_area]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

im = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.float32)
thr = float(sys.argv[2])
min_area = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
mask = im[..., 3] > 127
lum = ndimage.gaussian_filter(im[..., :3].mean(-1), 2.5)
d = ndimage.binary_closing(mask & (lum < thr), iterations=3) & mask
lab, n = ndimage.label(d)
for i, sl in enumerate(ndimage.find_objects(lab), 1):
    comp = lab[sl] == i
    if comp.sum() < min_area:
        continue
    ys, xs = np.nonzero(comp)
    print(f"area {comp.sum():7d} box x {sl[1].start}-{sl[1].stop} y {sl[0].start}-{sl[0].stop} "
          f"centre ({sl[1].start + xs.mean():.0f}, {sl[0].start + ys.mean():.0f})")
