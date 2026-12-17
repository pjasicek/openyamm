#!/usr/bin/env python3
"""Reviewer 2: tier C waist (skull belt) against the base outline, and haze maps (alpha >= 4) for C 00/01/02."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troll_claude/references_hd")
BASE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m480_claude/references_hd")
WORK = ROOT / "reviews" / "work_r2"
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
BOX = {"00_three_quarter.png": (280, 640, 760, 900), "01_front.png": (260, 640, 760, 900),
       "02_back.png": (260, 640, 760, 900), "03_left.png": (300, 620, 760, 900),
       "04_right.png": (300, 620, 760, 900)}
crops = []
for v in VIEWS:
    m = np.array(Image.open(ROOT / "tier_c" / v).convert("RGBA"))
    b = np.array(Image.open(BASE / v).convert("RGBA"))[..., 3] >= 128
    al = m[..., 3:4] / 255.0
    out = (m[..., :3] * al + 70 * (1 - al)).astype(np.uint8)
    out[ndimage.binary_dilation(b & ~ndimage.binary_erosion(b))] = (255, 30, 30)
    crops.append(Image.fromarray(out).crop(BOX[v]))
sheet = Image.new("RGB", (sum(c.width for c in crops) + 40, 260), "white")
x = 0
for c in crops:
    sheet.paste(c, (x, 0))
    x += c.width + 10
sheet.save(WORK / "waist_C.png")
for v in VIEWS[:3]:
    a = np.array(Image.open(ROOT / "tier_c" / v).convert("RGBA"))[..., 3].astype(int)
    fig = a >= 128
    vis = np.zeros(a.shape + (3,), np.uint8)
    vis[fig] = (60, 60, 160)
    hz = (a > 0) & ~fig
    vis[hz] = np.stack([np.clip(a[hz] * 12, 0, 255)] * 3, axis=1)
    Image.fromarray(vis).resize((512, 768)).save(WORK / f"hazemap_C_{v}")
    near = ndimage.binary_dilation(fig, iterations=6) & ~fig
    print(v, "alpha>=8 outside fig:", int(((a >= 8) & ~fig & ~ndimage.binary_dilation(fig, iterations=6)).sum()),
          "fringe 1-6px alpha 20-127:", int((near & (a >= 20)).sum()))
