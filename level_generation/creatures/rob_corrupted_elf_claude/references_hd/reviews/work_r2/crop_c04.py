#!/usr/bin/env python3
"""C 04 head at x2: master on checker, conform fill map, preconform draft, base."""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
T = HERE.parents[1] / "tier_c"
BASE = HERE.parents[3] / "mm7_m154_claude" / "references_hd" / "04_right.png"
BOX = (400, 20, 680, 360)


def checker(im):
    a = np.array(im.convert("RGBA"))
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    chk = np.where(((yy // 8) + (xx // 8)) % 2 == 0, 200, 235).astype(np.uint8)
    bg = np.stack([chk] * 3, axis=2).astype(float)
    al = a[..., 3:4].astype(float) / 255
    return Image.fromarray((a[..., :3] * al + bg * (1 - al)).astype(np.uint8))


parts = [checker(Image.open(p).crop(BOX)) for p in
         [BASE, T / "04_right.png", T / "raw" / "preconform" / "04_right.png"]]
parts.append(Image.open(T / "raw" / "conform_fill_04_right.png").convert("RGB").crop(BOX))
w, h = parts[0].size
out = Image.new("RGB", (w * 4 * 2, h * 2), "white")
for i, p in enumerate(parts):
    out.paste(p.resize((w * 2, h * 2), Image.NEAREST), (i * w * 2, 0))
out.save(HERE / "crop_C_04_head.png")
