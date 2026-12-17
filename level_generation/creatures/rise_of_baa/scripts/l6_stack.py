#!/usr/bin/env python3
"""Lane L6: stack images vertically, each under a label strip.
Usage: l6_stack.py <out png> <label> <png> [<label> <png> ...]"""
import sys

from PIL import Image, ImageDraw

out, rest = sys.argv[1], sys.argv[2:]
pairs = list(zip(rest[0::2], rest[1::2]))
ims = [(lab, Image.open(p).convert('RGB')) for lab, p in pairs]
w = max(im.width for _, im in ims)
h = sum(im.height + 22 for _, im in ims)
sheet = Image.new('RGB', (w, h), (20, 20, 20))
d = ImageDraw.Draw(sheet)
y = 0
for lab, im in ims:
    d.text((6, y + 5), lab, fill=(255, 255, 0))
    sheet.paste(im, (0, y + 22))
    y += im.height + 22
sheet.save(out)
print('wrote', out, sheet.size)
