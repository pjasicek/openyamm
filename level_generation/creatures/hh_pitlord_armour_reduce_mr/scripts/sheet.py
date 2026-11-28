#!/usr/bin/env python3
"""Stack render_many.py shots into one labelled sheet: sheet.py <out.jpg> <dir> <mode> <stem>[=label]..."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
out, folder, mode, items = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4:]
rows = []
for it in items:
    stem, _, label = it.partition('=')
    shots = sorted(folder.glob(f'{stem}.{mode}.*.png'), key=lambda p: int(p.suffixes[-2][1:]))
    ims = [Image.open(p).convert('RGB') for p in shots]
    row = Image.new('RGB', (sum(i.width for i in ims), ims[0].height))
    x = 0
    for i in ims:
        row.paste(i, (x, 0)); x += i.width
    ImageDraw.Draw(row).text((6, 6), label or stem, fill=(255, 255, 120))
    rows.append(row)
sheet = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
sheet.save(out, quality=90)
print('SHEET', out, sheet.size)
