#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator, swordsman tier B reviews): 02_back has the tabard's back halves the wrong way
round (white on the image left, his left). Maestro and 01 have one colour per side: magenta on his left, white on his
right, front and back. Inside the back panel's polygon the two cloth colours are swapped: each pixel of one class takes
the other class's median colour scaled by its own brightness relative to its class median (weave and folds kept).
Pixels of neither class (belt, steel, trim) are untouched. The original goes to raw/pre_swap/02_back.png.

    l1_swordsman_b02_swap.py
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_swordsman_claude/references_hd/tier_b")
POLY = [(387, 330), (650, 330), (652, 600), (660, 878), (364, 878), (366, 600)]


def main() -> None:
    keep = R / "raw/pre_swap"
    keep.mkdir(parents=True, exist_ok=True)
    if not (keep / "02_back.png").exists():
        shutil.copy2(R / "02_back.png", keep / "02_back.png")
    im = np.asarray(Image.open(keep / "02_back.png").convert("RGBA")).astype(np.float32)
    rgb = im[..., :3]
    poly = Image.new("L", (im.shape[1], im.shape[0]), 0)
    ImageDraw.Draw(poly).polygon(POLY, fill=255)
    inside = (np.asarray(poly) > 0) & (im[..., 3] > 127)
    mx, mn = rgb.max(2), rgb.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    lum = rgb.mean(2)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    white0 = inside & (sat < 0.2) & (mx > 70) & (r >= b + 3)    # warm cloth; the steel is neutral or bluish
    mag0 = inside & (sat > 0.3) & (r > g + 40) & (b > g + 10)
    cw, cm = np.median(rgb[white0], 0), np.median(rgb[mag0], 0)
    # regions, not pixels: a 9 px vote, so the weave's highlights and shadows follow their cloth
    wv = ndimage.uniform_filter(white0.astype(np.float32), 9)
    mv = ndimage.uniform_filter(mag0.astype(np.float32), 9)
    white = inside & (wv > 0.45) & (wv > mv)
    magenta = inside & (mv > 0.45) & (mv >= wv)
    lw, lm = np.median(lum[white0]), np.median(lum[mag0])
    out = rgb.copy()
    out[white] = np.clip(cm[None] * (lum[white] / lw)[:, None], 0, 255)
    out[magenta] = np.clip(cw[None] * (lum[magenta] / lm)[:, None], 0, 255)
    res = np.dstack([out, im[..., 3]]).round().astype(np.uint8)
    Image.fromarray(res).save(R / "02_back.png")
    print(f"02_back.png: white {int(white.sum())} px -> magenta {cm.round()}, magenta {int(magenta.sum())} px -> white {cw.round()}")


main()
