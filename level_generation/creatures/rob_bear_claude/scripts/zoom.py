#!/usr/bin/env python3
"""Crop a box from a PNG over grey and enlarge it (nearest), for counting toes and claws.

    zoom.py <in.png> <out.png> <x0> <y0> <x1> <y1> [factor]
"""
import sys

from PIL import Image

src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
k = int(sys.argv[7]) if len(sys.argv) > 7 else 2
im = Image.open(src).convert("RGBA").crop((x0, y0, x1, y1))
bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
bg = bg.resize((im.width * k, im.height * k), Image.NEAREST)
bg.convert("RGB").save(out)
print(out, bg.size)
