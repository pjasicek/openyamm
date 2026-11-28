#!/usr/bin/env python3
"""Stack labelled images vertically: stack.py <out> <img> <label> [<img> <label>...]"""
import sys
from PIL import Image, ImageDraw
out, rest = sys.argv[1], sys.argv[2:]
ims = [(Image.open(rest[i]).convert('RGB'), rest[i + 1]) for i in range(0, len(rest), 2)]
w = max(i.size[0] for i, _ in ims)
h = sum(i.size[1] + 22 for i, _ in ims)
sheet = Image.new('RGB', (w, h), (24, 24, 28))
y = 0
d = ImageDraw.Draw(sheet)
for im, label in ims:
    d.text((6, y + 5), label, fill=(235, 235, 235))
    sheet.paste(im, (0, y + 22))
    y += im.size[1] + 22
sheet.save(out, quality=90) if out.endswith('.jpg') else sheet.save(out)
