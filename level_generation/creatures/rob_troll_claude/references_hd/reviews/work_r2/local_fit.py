#!/usr/bin/env python3
"""Reviewer 2: master paint with the base outline (red) for local regions (head, hands, feet) per tier and view."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_troll_claude/references_hd")
BASE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m480_claude/references_hd")
WORK = ROOT / "reviews" / "work_r2"
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
# regions as (x0, y0, x1, y1) fractions of the canvas, per view: head, image-left hand, image-right hand, feet
REG = {
    "00_three_quarter.png": [(0.3, 0.0, 0.75, 0.25), (0.0, 0.5, 0.3, 0.72), (0.75, 0.5, 1.0, 0.72), (0.15, 0.82, 0.95, 1.0)],
    "01_front.png": [(0.3, 0.0, 0.7, 0.25), (0.0, 0.5, 0.3, 0.72), (0.7, 0.5, 1.0, 0.72), (0.15, 0.82, 0.85, 1.0)],
    "02_back.png": [(0.3, 0.0, 0.7, 0.25), (0.0, 0.5, 0.3, 0.72), (0.7, 0.5, 1.0, 0.72), (0.12, 0.82, 0.88, 1.0)],
    "03_left.png": [(0.25, 0.0, 0.75, 0.25), (0.3, 0.5, 0.7, 0.72), (0.3, 0.38, 0.75, 0.7), (0.3, 0.82, 0.75, 1.0)],
    "04_right.png": [(0.3, 0.0, 0.75, 0.25), (0.35, 0.5, 0.75, 0.72), (0.3, 0.38, 0.75, 0.7), (0.3, 0.82, 0.75, 1.0)],
}


def contour(m):
    return m & ~ndimage.binary_erosion(m)


def render(master, base_a):
    h, w = base_a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    chk = np.where(((yy // 16) + (xx // 16)) % 2 == 0, 60, 90).astype(float)
    al = master[..., 3:4].astype(float) / 255
    out = master[..., :3] * al + np.stack([chk] * 3, axis=2) * (1 - al)
    out = out.astype(np.uint8)
    b = base_a >= 128
    m = master[..., 3] >= 128
    out[ndimage.binary_dilation(contour(b))] = (255, 30, 30)
    out[contour(m)] = (0, 255, 255)
    return out


for tier, sub in (("A", ROOT), ("B", ROOT / "tier_b"), ("C", ROOT / "tier_c")):
    for v in VIEWS:
        master = np.array(Image.open(sub / v).convert("RGBA"))
        base_a = np.array(Image.open(BASE / v).convert("RGBA"))[..., 3]
        img = Image.fromarray(render(master, base_a))
        crops = []
        for (x0, y0, x1, y1) in REG[v]:
            c = img.crop((int(x0 * 1024), int(y0 * 1536), int(x1 * 1024), int(y1 * 1536)))
            k = 380 / c.height
            crops.append(c.resize((int(c.width * k), 380), Image.LANCZOS))
        sheet = Image.new("RGB", (sum(c.width for c in crops) + 10 * len(crops), 380), "white")
        x = 0
        for c in crops:
            sheet.paste(c, (x, 0))
            x += c.width + 10
        sheet.save(WORK / f"local_{tier}_{v}")
