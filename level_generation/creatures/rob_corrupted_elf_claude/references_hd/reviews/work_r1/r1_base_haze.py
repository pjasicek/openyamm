#!/usr/bin/env python3
"""Haze (alpha > 0 more than 3 px outside the alpha>=128 figure) in the five base master sets, for calibration."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
for base in ("mm7_m154_claude", "mm7_m218_claude", "mm7_m190_claude", "mm6_thf_rebuild_claude", "mm8_m480_claude"):
    out = []
    for v in ("00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"):
        al = np.array(Image.open(C / base / "references_hd" / v).convert("RGBA"))[..., 3]
        m = al >= 128
        far = ndimage.distance_transform_edt(~ndimage.binary_dilation(m, iterations=3)) > 0
        hz = (al > 0) & far
        out.append(f"{v[:2]} {int(hz.sum())}/{int(al[hz].max()) if hz.any() else 0}")
    print(base, " ".join(out))
