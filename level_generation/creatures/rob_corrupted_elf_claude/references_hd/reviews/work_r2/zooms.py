#!/usr/bin/env python3
"""Local fit zooms (head, hands, feet): rows base / master / overlay, columns the five views, one image per tier+region."""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
C = HERE.parents[3]
P = C / "rob_corrupted_elf_claude" / "references_hd"
B = C / "mm7_m154_claude" / "references_hd"
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
CELL = 300


def checker(img):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    chk = np.where(((yy // 16) + (xx // 16)) % 2 == 0, 200, 235).astype(np.uint8)
    bg = np.stack([chk] * 3, axis=2).astype(float)
    al = img[..., 3:4].astype(float) / 255
    return Image.fromarray((img[..., :3] * al + bg * (1 - al)).astype(np.uint8))


def overlay(m, b):
    o = np.full(m.shape + (3,), 255, np.uint8)
    o[m & b] = (150, 150, 150)
    o[b & ~m] = (230, 30, 30)
    o[m & ~b] = (30, 60, 230)
    return Image.fromarray(o)


def boxes(b):
    rows = np.where(b.any(axis=1))[0]
    top, bot = rows[0], rows[-1]
    hgt = bot - top
    out = {}
    hr = b[top:top + int(hgt * 0.13)]
    cols = np.where(hr.any(axis=0))[0]
    cx = (cols[0] + cols[-1]) // 2
    out["head"] = (cx - 170, top - 30, cx + 170, top + int(hgt * 0.22))
    band = b[top + int(hgt * 0.45):top + int(hgt * 0.62)]
    cols = np.where(band.any(axis=0))[0]
    out["handL"] = (cols[0] - 20, top + int(hgt * 0.40), cols[0] + 220, top + int(hgt * 0.62))
    out["handR"] = (cols[-1] - 220, top + int(hgt * 0.40), cols[-1] + 20, top + int(hgt * 0.62))
    cols = np.where(b[top + int(hgt * 0.86):bot].any(axis=0))[0]
    out["feet"] = (cols[0] - 20, top + int(hgt * 0.86), cols[-1] + 20, bot + 15)
    return out


def fit(im):
    s = CELL / max(im.width, im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


for tier, d in [("A", P), ("B", P / "tier_b"), ("C", P / "tier_c")]:
    for region in ["head", "handL", "handR", "feet"]:
        sheet = Image.new("RGB", (CELL * 5, CELL * 3), "white")
        for i, v in enumerate(VIEWS):
            bi = np.array(Image.open(B / v).convert("RGBA"))
            mi = np.array(Image.open(d / v).convert("RGBA"))
            bm, mm = bi[..., 3] >= 128, mi[..., 3] >= 128
            box = boxes(bm)[region]
            for r, im in enumerate([checker(bi), checker(mi), overlay(mm, bm)]):
                sheet.paste(fit(im.crop(box)), (i * CELL, r * CELL))
        sheet.save(HERE / f"zoom_{tier}_{region}.png")
