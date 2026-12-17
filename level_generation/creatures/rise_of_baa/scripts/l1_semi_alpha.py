#!/usr/bin/env python3
"""Lane L1 helper: count semi-transparent pixels (alpha 1-254) per master, to find soft halos.

    l1_semi_alpha.py <png> [<png> ...]
"""
import sys

import numpy as np
from PIL import Image

for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert("RGBA"))[:, :, 3]
    semi = (a > 0) & (a < 255)
    low = (a > 0) & (a < 128)
    print(f"{f.split('creatures/')[-1]}: semi {int(semi.sum())} low(<128) {int(low.sum())} opaque {int((a == 255).sum())}")
