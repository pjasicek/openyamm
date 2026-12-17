#!/usr/bin/env python3
"""Lane L1: the same crop of several PNGs over grey with a labelled grid in canvas coordinates (every <step> px),
enlarged, side by side, for drawing part polygons.

    l1_grid_crop.py <out.png> <x0> <y0> <x1> <y1> <scale> <step> <png> ...
"""
import sys

from PIL import Image, ImageDraw

out = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
scale, step, paths = float(sys.argv[6]), int(sys.argv[7]), sys.argv[8:]
tiles = []
for p in paths:
    im = Image.open(p).convert("RGBA").crop((x0, y0, x1, y1))
    bg = Image.new("RGBA", im.size, (150, 150, 150, 255))
    bg.alpha_composite(im)
    bg = bg.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(bg)
    for x in range((x0 + step - 1) // step * step, x1, step):
        sx = (x - x0) * scale
        d.line([(sx, 0), (sx, bg.height)], fill=(255, 255, 0, 160) if x % (step * 5) == 0 else (40, 40, 40, 140))
        d.text((sx + 2, 2), str(x), fill=(255, 255, 255, 255))
    for y in range((y0 + step - 1) // step * step, y1, step):
        sy = (y - y0) * scale
        d.line([(0, sy), (bg.width, sy)], fill=(255, 255, 0, 160) if y % (step * 5) == 0 else (40, 40, 40, 140))
        d.text((2, sy + 2), str(y), fill=(255, 255, 255, 255))
    tiles.append(bg.convert("RGB"))
sheet = Image.new("RGB", (sum(t.width for t in tiles) + 6 * (len(tiles) - 1), max(t.height for t in tiles)), (0, 0, 0))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 6
sheet.save(out)
print(out, sheet.size)
