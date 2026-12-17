#!/usr/bin/env python3
"""Crop over grey, enlarge, and draw a labelled grid in image coordinates (every <step> px).

    grid_zoom.py <in.png> <out.png> <x0> <y0> <x1> <y1> [factor] [step]
"""
import sys

from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
k = int(sys.argv[7]) if len(sys.argv) > 7 else 3
step = int(sys.argv[8]) if len(sys.argv) > 8 else 10
im = Image.open(src).convert("RGBA").crop((x0, y0, x1, y1))
bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
bg = bg.resize((im.width * k, im.height * k), Image.NEAREST).convert("RGB")
d = ImageDraw.Draw(bg)
f = ImageFont.load_default()
for x in range((x0 // step + 1) * step, x1, step):
    major = x % (step * 5) == 0
    d.line([((x - x0) * k, 0), ((x - x0) * k, bg.height)], fill=(0, 255, 255) if major else (0, 120, 140), width=1)
    if major:
        d.text(((x - x0) * k + 2, 2), str(x), fill=(255, 255, 0), font=f)
for y in range((y0 // step + 1) * step, y1, step):
    major = y % (step * 5) == 0
    d.line([(0, (y - y0) * k), (bg.width, (y - y0) * k)], fill=(0, 255, 255) if major else (0, 120, 140), width=1)
    if major:
        d.text((2, (y - y0) * k + 2), str(y), fill=(255, 255, 0), font=f)
bg.save(out)
print(out, bg.size)
