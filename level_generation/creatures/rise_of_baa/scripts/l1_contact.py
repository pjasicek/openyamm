#!/usr/bin/env python3
"""Lane L1 helper: a contact sheet, one row per master folder (00, 01, 02, 03, 04 over grey), with labels.

    l1_contact.py <out.png> <row height> <folder> [<folder> ...]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

VIEWS = ["00_three_quarter", "01_front", "02_back", "03_left", "04_right"]
out, rh = sys.argv[1], int(sys.argv[2])
rows = []
for d in sys.argv[3:]:
    tiles = []
    for v in VIEWS:
        p = Path(d) / f"{v}.png"
        if not p.exists():
            tiles.append(Image.new("RGBA", (rh * 2 // 3, rh), (60, 60, 60, 255)))
            continue
        im = Image.open(p).convert("RGBA")
        w = round(im.width * rh / im.height)
        tiles.append(im.resize((w, rh), Image.LANCZOS))
    rows.append((d, tiles))
W = max(sum(t.width + 4 for t in ts) for _, ts in rows) + 4
H = sum(rh + 22 for _ in rows)
canvas = Image.new("RGBA", (W, H), (128, 128, 128, 255))
dr = ImageDraw.Draw(canvas)
y = 0
for d, ts in rows:
    label = d.split("creatures/")[-1].replace("/references_hd", "")
    dr.text((4, y + 4), label, fill=(0, 0, 0, 255))
    x = 4
    for t in ts:
        canvas.alpha_composite(t, (x, y + 20))
        x += t.width + 4
    y += rh + 22
canvas.save(out)
print(out, canvas.size)
