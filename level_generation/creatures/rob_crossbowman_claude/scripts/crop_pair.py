#!/usr/bin/env python3
"""Two same-size images cropped to one box, side by side at full size. Usage: crop_pair.py <a> <b> <x0,y0,x1,y1> <out>"""
import sys

from PIL import Image

a, b, box, out = sys.argv[1:5]
box = tuple(int(v) for v in box.split(','))
ia, ib = (Image.open(p).convert('RGBA').crop(box) for p in (a, b))
s = Image.new('RGB', (ia.width * 2, ia.height), (128, 128, 128))
s.paste(ia, (0, 0), ia)
s.paste(ib, (ia.width, 0), ib)
s.save(out)
print('WROTE', out)
