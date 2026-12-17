#!/usr/bin/env python3
"""Lane L1: one look at an R family: each tier's Maestro standing_views.png stacked, plus the base's five masters.

    l1_family_sheet.py <out.png> <base references_hd dir> <set> [<set> ...]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

NATIVE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native")
ORDER = ["01_front.png", "00_three_quarter.png", "04_right.png", "03_left.png", "02_back.png"]
ROW_H = 300

out, base, sets = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
rows = []
for s in sets:
    im = Image.open(NATIVE / s / "standing_views.png").convert("RGBA")
    k = ROW_H / im.height
    rows.append((s, im.resize((round(im.width * k), ROW_H), Image.LANCZOS)))
tiles = []
for n in ORDER:
    p = base / n
    if p.exists():
        im = Image.open(p).convert("RGBA")
        k = ROW_H / im.height
        tiles.append(im.resize((round(im.width * k), ROW_H), Image.LANCZOS))
brow = Image.new("RGBA", (sum(t.width for t in tiles), ROW_H), (0, 0, 0, 0))
x = 0
for t in tiles:
    brow.alpha_composite(t, (x, 0))
    x += t.width
rows.append(("base", brow))
W = max(r.width for _, r in rows) + 90
sheet = Image.new("RGBA", (W, (ROW_H + 6) * len(rows)), (128, 128, 128, 255))
d = ImageDraw.Draw(sheet)
for i, (name, r) in enumerate(rows):
    sheet.alpha_composite(r, (90, i * (ROW_H + 6)))
    d.text((4, i * (ROW_H + 6) + 4), name, fill=(0, 0, 0, 255))
sheet.convert("RGB").save(out)
print(out, sheet.size)
