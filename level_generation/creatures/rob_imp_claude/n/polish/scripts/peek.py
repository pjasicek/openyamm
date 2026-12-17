#!/usr/bin/env python3
"""Side-by-side crops of texture images (same UV box from each), for reading.
Usage: peek.py <out.png> <x0> <y0> <x1> <y1> (fractions 0..1) <img>... [--size N]"""
import sys
from PIL import Image
a = sys.argv[1:]
size = 700
if '--size' in a:
    i = a.index('--size'); size = int(a[i + 1]); del a[i:i + 2]
out = a[0]; box = [float(x) for x in a[1:5]]; imgs = a[5:]
tiles = []
for p in imgs:
    im = Image.open(p).convert('RGB')
    w, h = im.size
    c = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    s = size / max(c.size)
    tiles.append(c.resize((max(1, int(c.size[0] * s)), max(1, int(c.size[1] * s))), Image.LANCZOS))
W = sum(t.size[0] for t in tiles) + 8 * (len(tiles) - 1); H = max(t.size[1] for t in tiles)
sheet = Image.new('RGB', (W, H), (40, 40, 40)); x = 0
for t in tiles:
    sheet.paste(t, (x, 0)); x += t.size[0] + 8
sheet.save(out)
print(out, sheet.size)
