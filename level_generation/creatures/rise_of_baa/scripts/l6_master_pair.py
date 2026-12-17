#!/usr/bin/env python3
"""Lane L6: before | after | base-outline overlay of one master crop (on green), to check a master fix.
Usage: l6_master_pair.py <before.png> <after.png> <base master.png> <x0> <y0> <x1> <y1> <out.png> [scale]"""
import sys

import numpy as np
from PIL import Image

a, b, base = (Image.open(p).convert('RGBA') for p in sys.argv[1:4])
x0, y0, x1, y1 = map(int, sys.argv[4:8])
out = sys.argv[8]
k = float(sys.argv[9]) if len(sys.argv) > 9 else 2
tiles = []
for im in (a, b):
    bg = Image.new('RGBA', im.size, (0, 110, 0, 255))
    tiles.append(Image.alpha_composite(bg, im).crop((x0, y0, x1, y1)))
# overlay: after on green with the base outline in magenta
arr = np.array(tiles[1].convert('RGB'))
ba = np.array(base)[y0:y1, x0:x1, 3] >= 128
edge = ba ^ np.roll(ba, 1, 0) | ba ^ np.roll(ba, 1, 1)
arr[edge] = (255, 0, 255)
tiles.append(Image.fromarray(arr).convert('RGBA'))
w, h = int((x1 - x0) * k), int((y1 - y0) * k)
sheet = Image.new('RGB', (3 * w + 20, h), 'black')
for i, t in enumerate(tiles):
    sheet.paste(t.convert('RGB').resize((w, h)), (i * (w + 10), 0))
sheet.save(out)
