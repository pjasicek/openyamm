"""crop.py <out.png> <scale> <img> <x0> <y0> <x1> <y1> [<img> ...]: crops on grey, plus an alpha view, side by side."""
import sys

import numpy as np
from PIL import Image

out, scale = sys.argv[1], float(sys.argv[2])
args = sys.argv[3:]
tiles = []
for i in range(0, len(args), 5):
    p = args[i]
    box = tuple(int(v) for v in args[i + 1:i + 5])
    im = Image.open(p).convert("RGBA").crop(box)
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    a = np.asarray(im)[..., 3]
    al = Image.fromarray(a).convert("RGB")
    size = (int(im.width * scale), int(im.height * scale))
    tiles += [bg.convert("RGB").resize(size, Image.LANCZOS), al.resize(size, Image.NEAREST)]
w = sum(t.width for t in tiles) + 6 * len(tiles)
h = max(t.height for t in tiles)
sheet = Image.new("RGB", (w, h), (30, 30, 30))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 6
sheet.save(out)
