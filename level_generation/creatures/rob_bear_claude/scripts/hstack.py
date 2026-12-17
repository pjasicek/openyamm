#!/usr/bin/env python3
"""Stack PNGs side by side (same height, scaled), labelled with their file names.

    hstack.py <out.png> <in.png>... [--height 400]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

args = sys.argv[1:]
h = 400
if '--height' in args:
    i = args.index('--height')
    h = int(args[i + 1])
    del args[i:i + 2]
out, ins = args[0], args[1:]
tiles = []
for p in ins:
    im = Image.open(p).convert('RGB')
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    ImageDraw.Draw(im).text((6, 4), Path(p).stem, fill=(200, 0, 0))
    tiles.append(im)
sheet = Image.new('RGB', (sum(t.width for t in tiles) + 4 * (len(tiles) - 1), h), (40, 40, 40))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 4
sheet.save(out)
print(out, sheet.size)
