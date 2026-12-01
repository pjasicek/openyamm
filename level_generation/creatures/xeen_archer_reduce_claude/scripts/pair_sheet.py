#!/usr/bin/env python3
"""Side-by-side review sheet: for each listed render name, the installed render (left) and the reduced one (right),
labelled, in rows of PER pairs. Usage: pair_sheet.py <before prefix> <after prefix> <out.png> <name>... (env PER=3,
SCALE=1.0); a render is <prefix>_<name>.png"""
import os
import sys
from PIL import Image, ImageDraw
bp, ap, out, names = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
PER = int(os.environ.get('PER', '3')); SC = float(os.environ.get('SCALE', '1.0'))
pairs = []
for n in names:
    a = Image.open(f'{bp}_{n}.png').convert('RGB'); b = Image.open(f'{ap}_{n}.png').convert('RGB')
    if SC != 1.0:
        a = a.resize((int(a.width * SC), int(a.height * SC))); b = b.resize((int(b.width * SC), int(b.height * SC)))
    pairs.append((n, a, b))
w, h = pairs[0][1].size
rows = (len(pairs) + PER - 1) // PER
sheet = Image.new('RGB', (PER * (2 * w + 12), rows * (h + 22)), (255, 255, 255)); d = ImageDraw.Draw(sheet)
for i, (n, a, b) in enumerate(pairs):
    x = (i % PER) * (2 * w + 12); y = (i // PER) * (h + 22)
    sheet.paste(a, (x, y + 20)); sheet.paste(b, (x + w, y + 20))
    d.text((x + 4, y + 4), f'{n}: installed | reduced', fill=(0, 0, 0))
sheet.save(out)
print('SHEET', out, sheet.size)
