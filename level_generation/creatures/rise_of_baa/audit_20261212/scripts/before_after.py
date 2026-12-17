#!/usr/bin/env python3
"""Before/after sheet for a fix lane: pairs <before dir>/<name>.jpg and <after dir>/<name>.jpg side by side, one row
per panel name, labelled. Usage: before_after.py <before raw dir> <after raw dir> <out png> <title> name [name ...]
       [--scale 0.5]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

args = sys.argv[1:]
scale = 0.5
if '--scale' in args:
    i = args.index('--scale'); scale = float(args[i + 1]); del args[i:i + 2]
bdir, adir, out, title, names = Path(args[0]), Path(args[1]), args[2], args[3], args[4:]
cell = int(800 * scale)
W = 2 * cell + 10; Hh = 30
sheet = Image.new('RGB', (W, Hh + len(names) * (cell + 22)), (30, 30, 30))
dr = ImageDraw.Draw(sheet)
dr.text((8, 8), title + '   (left: before, right: after)', fill=(255, 255, 255))
for k, n in enumerate(names):
    y = Hh + k * (cell + 22)
    dr.text((8, y + 3), n, fill=(220, 220, 120))
    for j, d in enumerate((bdir, adir)):
        p = d / f'{n}.jpg'
        if p.exists():
            sheet.paste(Image.open(p).convert('RGB').resize((cell, cell)), (j * (cell + 10), y + 20))
        else:
            dr.text((j * (cell + 10) + 10, y + 60), 'missing', fill=(255, 80, 80))
sheet.save(out)
print('SHEET', out, sheet.size)
