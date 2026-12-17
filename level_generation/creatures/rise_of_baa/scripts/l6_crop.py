#!/usr/bin/env python3
"""Lane L6: crop a region of an image (to read a sheet row at full size), optionally scaled up.
Usage: l6_crop.py <in png> <out png> <x0> <y0> <x1> <y1> [scale]"""
import sys

from PIL import Image

src, dst = sys.argv[1:3]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
s = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
im = Image.open(src).crop((x0, y0, x1, y1))
if s != 1.0:
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
im.save(dst)
print('wrote', dst, im.size)
