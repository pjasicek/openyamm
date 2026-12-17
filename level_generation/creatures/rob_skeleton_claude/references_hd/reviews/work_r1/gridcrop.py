#!/usr/bin/env python3
"""gridcrop.py <out> x0 y0 x1 y1 scale <img> [<img> ...]: same crop of each image, side by side, grid every 10 px
(brighter every 50), labelled with absolute coordinates every 50 px."""
import sys

from PIL import Image, ImageDraw

out = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
s = int(sys.argv[6])
ims = []
for p in sys.argv[7:]:
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    c = Image.alpha_composite(bg, im).crop((x0, y0, x1, y1)).convert("RGB")
    c = c.resize((c.width * s, c.height * s), Image.NEAREST)
    d = ImageDraw.Draw(c)
    for x in range(x0 - x0 % 10, x1, 10):
        if x < x0:
            continue
        col = (0, 255, 255) if x % 50 == 0 else (0, 90, 90)
        d.line([((x - x0) * s, 0), ((x - x0) * s, c.height)], fill=col)
        if x % 50 == 0:
            d.text(((x - x0) * s + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(y0 - y0 % 10, y1, 10):
        if y < y0:
            continue
        col = (0, 255, 255) if y % 50 == 0 else (0, 90, 90)
        d.line([(0, (y - y0) * s), (c.width, (y - y0) * s)], fill=col)
        if y % 50 == 0:
            d.text((2, (y - y0) * s + 2), str(y), fill=(255, 255, 0))
    ims.append(c)
W = sum(i.width for i in ims) + 8 * (len(ims) - 1)
H = max(i.height for i in ims)
o = Image.new("RGB", (W, H))
x = 0
for i in ims:
    o.paste(i, (x, 0))
    x += i.width + 8
o.save(out)
