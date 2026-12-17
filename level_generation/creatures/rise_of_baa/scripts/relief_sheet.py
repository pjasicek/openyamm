#!/usr/bin/env python3
"""Two rows of viewer shots (same file names in both directories), labelled. Usage: relief_sheet.py <out> <dir A> <dir B>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out, a, b = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
names = sorted(p.name for p in a.glob('*.png') if (b / p.name).exists())
H = 520
rows = []
for d in (a, b):
    ims = [Image.open(d / n).convert('RGB') for n in names]
    ims = [im.resize((int(im.width * H / im.height), H), Image.LANCZOS) for im in ims]
    row = Image.new('RGB', (sum(im.width for im in ims) + 6 * len(ims), H + 26), (30, 30, 30))
    x = 0
    for im in ims:
        row.paste(im, (x, 26)); x += im.width + 6
    ImageDraw.Draw(row).text((8, 6), d.name, fill=(230, 230, 230))
    rows.append(row)
sheet = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), (30, 30, 30))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
sheet.save(out)
print(out, sheet.size)
