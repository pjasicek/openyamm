#!/usr/bin/env python3
"""Alpha histogram inside/outside the figure for base and tier masters (elf set)."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

C = Path(__file__).resolve().parents[4]
P = C / "rob_corrupted_elf_claude" / "references_hd"
B = C / "mm7_m154_claude" / "references_hd"
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
for label, d in [("base", B), ("A", P), ("B", P / "tier_b"), ("C", P / "tier_c")]:
    for v in VIEWS:
        a = np.array(Image.open(d / v).convert("RGBA"))[..., 3].astype(int)
        fig = a >= 128
        inner = ndimage.binary_erosion(fig, iterations=4)
        outer = ~ndimage.binary_dilation(fig, iterations=4)
        print(label, v, "inner<250:", int((inner & (a < 250)).sum()), "inner min:", int(a[inner].min()),
              "outer>0:", int((outer & (a > 0)).sum()), "outer>16:", int((outer & (a > 16)).sum()),
              "outer max:", int(a[outer].max()), "edge width px(16<a<240):", int(((a > 16) & (a < 240)).sum()))
