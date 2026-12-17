#!/usr/bin/env python3
"""Fringe (low alpha within 6 px outside the figure: count, mean RGB) and the largest base-only blobs per view."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

P = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_claude/references_hd")
V = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def fringe(a):
    al = a[..., 3]
    m = al >= 128
    ring = ndimage.binary_dilation(m, iterations=6) & ~m & (al > 16)
    rgb = a[..., :3][ring].astype(float)
    return int(ring.sum()), rgb.mean(axis=0).round(0).tolist() if ring.any() else []


for t, folder in (("base", B), ("A", P), ("B", P / "tier_b"), ("C", P / "tier_c")):
    for v in V:
        a = np.array(Image.open(folder / v).convert("RGBA"))
        n, mean = fringe(a)
        line = f"{t:4s} {v:22s} fringe {n:6d} meanRGB {mean}"
        if t != "base":
            m = a[..., 3] >= 128
            b = np.array(Image.open(B / v).convert("RGBA"))[..., 3] >= 128
            lab, k = ndimage.label(ndimage.binary_opening(b & ~m, iterations=2))
            if k:
                sizes = ndimage.sum(np.ones_like(lab), lab, range(1, k + 1))
                i = int(np.argmax(sizes)) + 1
                ys, xs = np.where(lab == i)
                line += f" | largest base-only blob {int(sizes[i - 1])} px box x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}"
        print(line)
