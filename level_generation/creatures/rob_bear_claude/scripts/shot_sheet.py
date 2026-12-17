#!/usr/bin/env python3
"""Labelled grid of viewer shots (review/shots/<name>.png), one row per list given, cropped to the viewport.

    shot_sheet.py <out.png> <cell height> "<title>:name,name,..." ["<title>:name,..." ...]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

SHOTS = Path(__file__).resolve().parents[1] / 'review' / 'shots'
out, h = sys.argv[1], int(sys.argv[2])
rows = []
for spec in sys.argv[3:]:
    title, names = spec.split(':', 1)
    ims = []
    for name in names.split(','):
        im = Image.open(SHOTS / f'{name}.png').convert('RGB')
        im = im.crop((0, 24, im.width, im.height - 34))          # viewer chrome and caption
        im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 4), name, fill=(255, 230, 120))
        ims.append(im)
    row = Image.new('RGB', (sum(i.width for i in ims) + 2 * (len(ims) - 1) + 150, h), (30, 30, 34))
    ImageDraw.Draw(row).text((6, h // 2 - 6), title, fill=(255, 255, 255))
    x = 150
    for im in ims:
        row.paste(im, (x, 0))
        x += im.width + 2
    rows.append(row)
W = max(r.width for r in rows)
sheet = Image.new('RGB', (W, sum(r.height for r in rows) + 2 * (len(rows) - 1)), (30, 30, 34))
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height + 2
sheet.save(out)
print(out, sheet.size)
