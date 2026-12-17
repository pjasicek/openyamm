#!/usr/bin/env python3
"""Reviewer 2: alpha histograms (figure interior, haze away from the figure) and haze maps for the troll masters."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troll_claude/references_hd")
BASE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m480_claude/references_hd")
WORK = ROOT / "reviews" / "work_r2"
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
for tier, sub in (("base", None), ("A", ROOT), ("B", ROOT / "tier_b"), ("C", ROOT / "tier_c")):
    for v in VIEWS:
        p = (BASE / v) if sub is None else (sub / v)
        im = np.array(Image.open(p).convert("RGBA"))
        a = im[..., 3]
        fig = a >= 128
        inner = ndimage.binary_erosion(fig, iterations=8)
        far = ~ndimage.binary_dilation(fig, iterations=6)
        haze = (a > 0) & far
        hz = a[haze]
        lum = im[..., :3].astype(float).mean(axis=2)
        print(f"{tier} {v[:2]} inner<255 {int((a[inner] < 255).sum()):7d} inner<240 {int((a[inner] < 240).sum()):6d} "
              f"inner_min {int(a[inner].min()):3d} haze_px {int(haze.sum()):6d} haze_max {int(hz.max()) if hz.size else 0:3d} "
              f"haze>=32 {int((hz >= 32).sum()):5d} haze_lum {float(lum[haze].mean()) if hz.size else 0:.0f}")
        if sub is not None and hz.size and (hz >= 16).sum() > 200:
            vis = np.zeros(a.shape + (3,), np.uint8)
            vis[fig] = (90, 90, 90)
            vis[haze] = np.stack([np.minimum(a[haze].astype(int) * 8, 255)] * 3, axis=1)
            Image.fromarray(vis).resize((512, 768)).save(WORK / f"haze_{tier}_{v}")
