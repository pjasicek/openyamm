#!/usr/bin/env python3
"""Crop a PNG: crop_png.py <in> <out> <x0> <y0> <x1> <y1> [scale]"""
import sys

from PIL import Image

im = Image.open(sys.argv[1])
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
c = im.crop((x0, y0, x1, y1))
if len(sys.argv) > 7:
    s = float(sys.argv[7])
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
c.save(sys.argv[2])
print(im.size, '->', c.size)
