"""Reviewer 3: faint alpha haze away from the body (alpha 1..64 farther than 6 px from alpha>128).

usage: faint_alpha.py <tier_dir> [<tier_dir> ...]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
for d in sys.argv[1:]:
    out = []
    for v in VIEWS:
        a = np.array(Image.open(f"{d}/{v}").convert("RGBA"))[:, :, 3]
        body = ndimage.binary_dilation(a > 128, iterations=6)
        far = ~body
        haze = far & (a > 0)
        out.append(f"{v[:2]}: haze {int(haze.sum())} px max {int(a[haze].max()) if haze.any() else 0}")
    print(d.split("creatures/")[1], " | ".join(out))
