#!/usr/bin/env python3
"""Lane L1: a master over its base master's outline (red) with a 50 px coordinate grid, for drawing polygons.

    l1_overlay_grid.py <master png> <base png> <out png> [x0 y0 x1 y1]
"""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

m = Image.open(sys.argv[1]).convert("RGBA")
b = np.asarray(Image.open(sys.argv[2]).convert("RGBA"))[:, :, 3] > 127
edge = b & ~ndimage.binary_erosion(b, iterations=2)
bg = Image.new("RGBA", m.size, (150, 150, 150, 255))
bg.alpha_composite(m)
arr = np.asarray(bg).copy()
arr[edge] = (255, 0, 0, 255)
im = Image.fromarray(arr)
d = ImageDraw.Draw(im)
for x in range(0, im.width, 50):
    d.line([(x, 0), (x, im.height)], fill=(0, 0, 255, 255) if x % 100 == 0 else (90, 90, 200, 255), width=1)
    if x % 100 == 0:
        d.text((x + 2, 2), str(x), fill=(0, 0, 0, 255))
for y in range(0, im.height, 50):
    d.line([(0, y), (im.width, y)], fill=(0, 0, 255, 255) if y % 100 == 0 else (90, 90, 200, 255), width=1)
    if y % 100 == 0:
        d.text((2, y + 2), str(y), fill=(0, 0, 0, 255))
if len(sys.argv) > 4:
    x0, y0, x1, y1 = map(int, sys.argv[4:8])
    im = im.crop((x0, y0, x1, y1))
    if len(sys.argv) > 8:
        k = float(sys.argv[8])
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
im.convert("RGB").save(sys.argv[3])
print(sys.argv[3], im.size)
