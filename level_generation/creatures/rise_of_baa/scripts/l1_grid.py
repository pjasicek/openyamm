#!/usr/bin/env python3
"""Lane L1, 2026-12-11: a crop of one or more images side by side with a labelled pixel grid (full-canvas
coordinates), for reading landmark positions.

    l1_grid.py <out.png> <x0> <y0> <x1> <y1> <scale> <step> <img>...
"""
import sys

from PIL import Image, ImageDraw

out = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
scale = float(sys.argv[6])
step = int(sys.argv[7])
tiles = []
for p in sys.argv[8:]:
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    t = bg.convert("RGB").crop((x0, y0, x1, y1))
    t = t.resize((round(t.width * scale), round(t.height * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(t)
    for x in range((x0 // step + 1) * step, x1, step):
        u = (x - x0) * scale
        d.line([(u, 0), (u, t.height)], fill=(0, 255, 255) if x % (step * 5) == 0 else (0, 140, 140), width=1)
        if x % (step * 5) == 0:
            d.text((u + 2, 2), str(x), fill=(255, 255, 0))
    for y in range((y0 // step + 1) * step, y1, step):
        v = (y - y0) * scale
        d.line([(0, v), (t.width, v)], fill=(0, 255, 255) if y % (step * 5) == 0 else (0, 140, 140), width=1)
        if y % (step * 5) == 0:
            d.text((2, v + 2), str(y), fill=(255, 255, 0))
    tiles.append(t)
W = sum(t.width for t in tiles) + 6 * (len(tiles) - 1)
sheet = Image.new("RGB", (W, tiles[0].height), (20, 20, 20))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 6
sheet.save(out)
print(out, sheet.size)
