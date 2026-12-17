#!/usr/bin/env python3
"""Lane L1: one look sheet with one row per master folder (00, 01, 02, 03, 04 over grey), for Claude's paint review.

    l1_tier_rows.py <out.png> <height px> <folder> ...
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
out, h, folders = Path(sys.argv[1]), int(sys.argv[2]), [Path(f) for f in sys.argv[3:]]
rows = []
for f in folders:
    tiles = []
    for v in VIEWS:
        im = Image.open(f / v).convert("RGBA")
        im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
        bg = Image.new("RGBA", im.size, (150, 150, 150, 255))
        bg.alpha_composite(im)
        tiles.append(bg.convert("RGB"))
    row = Image.new("RGB", (sum(t.width for t in tiles), h + 16), (90, 90, 90))
    x = 0
    for t in tiles:
        row.paste(t, (x, 16))
        x += t.width
    ImageDraw.Draw(row).text((4, 2), "/".join(f.parts[-3:]), fill=(255, 255, 255))
    rows.append(row)
sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows)), (90, 90, 90))
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height
sheet.save(out)
print(out, sheet.size)
