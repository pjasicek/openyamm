#!/usr/bin/env python3
"""Lane L1 helper: alpha histogram in bands, and the low-alpha pixels farther than N px from the alpha>=128 figure.

    l1_alpha_hist.py <png> [<png> ...]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert("RGBA"))[:, :, 3].astype(int)
    bands = [(0, 0), (1, 15), (16, 63), (64, 127), (128, 239), (240, 255)]
    h = " ".join(f"{lo}-{hi}:{int(((a >= lo) & (a <= hi)).sum())}" for lo, hi in bands)
    fig = a >= 128
    dist = ndimage.distance_transform_edt(~fig)
    far = int(((a > 0) & (a < 128) & (dist > 6)).sum())
    print(f"{f.split('creatures/')[-1]}: {h}; low alpha >6px from figure {far}")
