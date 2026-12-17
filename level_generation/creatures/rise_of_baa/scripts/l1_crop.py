#!/usr/bin/env python3
"""Lane L1 helper: the same crop of several PNGs side by side over grey 128, enlarged, for close inspection.

    python3 l1_crop.py <out.png> <x0> <y0> <x1> <y1> <scale> <png> [<png> ...]
"""
import sys

from PIL import Image

out = sys.argv[1]
box = tuple(int(v) for v in sys.argv[2:6])
scale = float(sys.argv[6])
tiles = []
for f in sys.argv[7:]:
    im = Image.open(f).convert("RGBA").crop(box)
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    tiles.append(bg.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS))
sheet = Image.new("RGB", (sum(t.width for t in tiles) + 8 * (len(tiles) - 1), tiles[0].height), (40, 40, 40))
x = 0
for t in tiles:
    sheet.paste(t.convert("RGB"), (x, 0))
    x += t.width + 8
sheet.save(out)
print(out, sheet.size)
