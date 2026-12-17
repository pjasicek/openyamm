#!/usr/bin/env python3
"""Lane M2: list dark low-saturation blobs (eye candidates) of a master view: centre, radius, area, fill.

    m2_dark_blobs.py <view.png> [lum max] [min area]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

a = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.float32)
lmax = float(sys.argv[2]) if len(sys.argv) > 2 else 50
amin = int(sys.argv[3]) if len(sys.argv) > 3 else 150
l = a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
sat = a[..., :3].max(-1) - a[..., :3].min(-1)
dark = (a[..., 3] >= 128) & (l < lmax) & (sat < 45)
dark = ndimage.binary_opening(dark, iterations=1)
lab, n = ndimage.label(dark)
for i in range(1, n + 1):
    ys, xs = np.where(lab == i)
    if len(ys) < amin:
        continue
    h, w = np.ptp(ys) + 1, np.ptp(xs) + 1
    print(f"cx {xs.mean():.0f} cy {ys.mean():.0f} h {h} w {w} area {len(ys)} fill {len(ys) / (h * w):.2f}")
