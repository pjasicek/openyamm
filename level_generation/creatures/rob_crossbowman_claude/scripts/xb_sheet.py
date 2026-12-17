#!/usr/bin/env python3
"""Contact sheet of PNG images (transparent ones over grey), labelled, `cols` per row, each scaled to `size` px high.
Usage: xb_sheet.py <out png> <size> <cols> <img> [<img> ...]   (an argument 'label=path' labels the cell)"""
import sys

from PIL import Image, ImageDraw

out, size, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
items = []
for a in sys.argv[4:]:
    lab, path = a.split('=', 1) if '=' in a and not a.startswith('/') else (a.rsplit('/', 2)[-2] + '/' + a.rsplit('/', 1)[-1], a)
    im = Image.open(path).convert('RGBA')
    w = max(1, round(im.width * size / im.height))
    im = im.resize((w, size), Image.Resampling.LANCZOS)
    bg = Image.new('RGBA', im.size, (96, 98, 104, 255))
    bg.alpha_composite(im)
    items.append((lab, bg))
cw = max(i.width for _, i in items)
rows = (len(items) + cols - 1) // cols
sheet = Image.new('RGB', (cw * cols, (size + 18) * rows), (30, 30, 30))
dr = ImageDraw.Draw(sheet)
for k, (lab, im) in enumerate(items):
    x, y = (k % cols) * cw, (k // cols) * (size + 18)
    sheet.paste(im.convert('RGB'), (x, y + 18))
    dr.text((x + 4, y + 3), lab, fill=(255, 255, 120))
sheet.save(out)
print('SHEET', out, sheet.size)
