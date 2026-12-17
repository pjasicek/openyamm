#!/usr/bin/env python3
"""Lane M2: split a serpentfly base master into wings and body by colour (wings: the pink-violet membranes and their
dark spots and veins, filled; body: the rest). Prints the wing components; --save writes the masks to
work_m2/fix1_masks/serp_wing_<view> for a crop check.

    m2_serp_parts.py [--save]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm9_dfly_claude/references_hd")
W = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_m2/fix1_masks")
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def wing_mask(base):
    px = base[..., :3]
    al = base[..., 3] >= 128
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    pinkviolet = al & (r > g + 40) & (b > g + 20)
    m = ndimage.binary_opening(pinkviolet, iterations=2)
    lab, n = ndimage.label(m)
    keep = np.zeros_like(m)
    for i in range(1, n + 1):
        comp = lab == i
        ys, xs = np.where(comp)
        s = len(ys)
        h, w = np.ptp(ys) + 1, np.ptp(xs) + 1
        thin_tube = min(h, w) < 0.2 * max(h, w) and s / (h * w) < 0.25
        if s > 3000:
            keep |= comp
            yield_info = (s, xs.min(), ys.min(), xs.max(), ys.max(), round(s / (h * w), 2))
            print("   comp", yield_info, "tube?" if thin_tube else "")
    keep = ndimage.binary_closing(keep, iterations=6)
    keep = ndimage.binary_fill_holes(keep) & al
    return keep


if __name__ == "__main__":
    for v in VIEWS:
        base = np.asarray(Image.open(B / v).convert("RGBA")).astype(np.float32)
        print(v)
        m = wing_mask(base)
        if "--save" in sys.argv:
            W.mkdir(parents=True, exist_ok=True)
            Image.fromarray((m * 255).astype(np.uint8)).save(W / f"serp_wing_{v}")
