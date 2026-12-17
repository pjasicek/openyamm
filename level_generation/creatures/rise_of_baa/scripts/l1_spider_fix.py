#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator, after reviews r1-r3 of rob_spider tier A):

1. 03_left had NINE legs: it is replaced by 04_right mirrored left-right (the old one goes to raw/rejected_9legs/).
2. One abdomen design in every view, 00/01's cream ground with purple blotches. 04 (and so the new 03) already has
   it. 02's abdomen was the inverse, purple ground with cream rosettes, so its two colours are SWAPPED inside the
   abdomen outline: each pixel's position t on the purple->cream axis gives the swapped colour lerp(cream, purple, t),
   plus the pixel's own brightness offset from that axis, so the shading, highlights and anti-aliased edges stay. The outline and every
   pixel outside the abdomen polygon are unchanged (the original goes to raw/pre_swap/).

    l1_spider_fix.py
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd")
# 02_back abdomen outline, read from rise_of_baa/work_l1/b3/spider02_grid.png (a few px inside the silhouette edge)
ABDOMEN_02 = [(765, 228), (820, 238), (858, 270), (876, 320), (877, 370), (858, 420), (800, 463), (765, 478),
              (730, 463), (672, 420), (663, 370), (665, 320), (682, 270), (720, 238)]


def mirror_03() -> None:
    keep = R / "raw/rejected_9legs"
    keep.mkdir(parents=True, exist_ok=True)
    if not (keep / "03_left.png").exists():
        shutil.copy2(R / "03_left.png", keep / "03_left.png")
    Image.open(R / "04_right.png").transpose(Image.FLIP_LEFT_RIGHT).save(R / "03_left.png")
    print("03_left.png = 04_right.png mirrored; the 9-leg view in raw/rejected_9legs/")


def swap_02() -> None:
    keep = R / "raw/pre_swap"
    keep.mkdir(parents=True, exist_ok=True)
    if not (keep / "02_back.png").exists():
        shutil.copy2(R / "02_back.png", keep / "02_back.png")
    im = np.asarray(Image.open(keep / "02_back.png").convert("RGBA")).astype(np.float32)
    rgb, a = im[:, :, :3], im[:, :, 3]
    poly = Image.new("L", (im.shape[1], im.shape[0]), 0)
    ImageDraw.Draw(poly).polygon(ABDOMEN_02, fill=255)
    hard = (np.asarray(poly) > 0) & (a > 200)
    lum = rgb.mean(axis=2)
    # reference colours: cream = bright and warm, purple = dark with blue > green
    cream_px = hard & (lum > 170) & (rgb[:, :, 0] > rgb[:, :, 2] + 25)
    purple_px = hard & (lum < 90) & (rgb[:, :, 2] > rgb[:, :, 1] + 8)
    cream = np.median(rgb[cream_px], axis=0)
    purple = np.median(rgb[purple_px], axis=0)
    axis = cream - purple
    t = np.clip(((rgb - purple) @ axis) / float(axis @ axis), 0, 1)
    base = purple[None, None, :] + t[:, :, None] * axis[None, None, :]
    shade = lum - base.mean(axis=2)
    swapped = cream[None, None, :] - t[:, :, None] * axis[None, None, :]
    out_rgb = np.clip(swapped + shade[:, :, None], 0, 255)
    soft = np.asarray(poly.filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32) / 255.0
    soft = soft * (a > 200)
    new = rgb * (1 - soft[:, :, None]) + out_rgb * soft[:, :, None]
    res = np.dstack([new, a]).round().astype(np.uint8)
    Image.fromarray(res).save(R / "02_back.png")
    print(f"02_back.png: swapped {int(hard.sum())} abdomen px; cream {cream.round()}, purple {purple.round()}")


mirror_03()
swap_02()
