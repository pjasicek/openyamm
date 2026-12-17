#!/usr/bin/env python3
"""Tile PNGs into one labelled sheet (system python, PIL): sheet_wr.py <out.png> <cols> <scale> <img1> <img2> ...
Labels are the file stems; scale resizes every tile (1.0 keeps them)."""
import sys

from PIL import Image, ImageDraw

out, cols, scale, files = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4:]
ims = [Image.open(f).convert('RGBA') for f in files]
if scale != 1.0:
    ims = [i.resize((int(i.width * scale), int(i.height * scale)), Image.LANCZOS) for i in ims]
w = max(i.width for i in ims)
h = max(i.height for i in ims)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGBA', (w * cols, (h + 18) * rows), (70, 70, 78, 255))
d = ImageDraw.Draw(sheet)
for k, (im, f) in enumerate(zip(ims, files)):
    x, y = (k % cols) * w, (k // cols) * (h + 18)
    sheet.alpha_composite(im, (x, y + 18))
    d.text((x + 4, y + 3), f.rsplit('/', 1)[-1].rsplit('.', 1)[0], fill=(255, 255, 255, 255))
sheet.convert('RGB').save(out)
print('SHEET', out, sheet.size)
