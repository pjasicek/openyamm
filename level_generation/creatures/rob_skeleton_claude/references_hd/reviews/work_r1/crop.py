#!/usr/bin/env python3
"""crop.py <src> <out> x0 y0 x1 y1 [scale] [bg grey 0-255 or 'chk']: crop, composite on grey, nearest upscale."""
import sys

from PIL import Image

src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
g = int(sys.argv[8]) if len(sys.argv) > 8 else 128
im = Image.open(src).convert("RGBA").crop((x0, y0, x1, y1))
bg = Image.new("RGBA", im.size, (g, g, g, 255))
im = Image.alpha_composite(bg, im).convert("RGB")
if scale != 1.0:
    im = im.resize((int(im.width * scale), int(im.height * scale)),
                   Image.NEAREST if scale > 1 else Image.LANCZOS)
im.save(out)
