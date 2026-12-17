"""Side-by-side crops: python3 crop.py out.png x0 y0 x1 y1 scale img1 [img2 ...] (each over a checker)."""
import sys

import numpy as np
from PIL import Image


def checker(w, h, s=16):
    yy, xx = np.mgrid[0:h, 0:w]
    c = np.where(((yy // s) + (xx // s)) % 2 == 0, 90, 130).astype(np.uint8)
    return Image.fromarray(np.dstack([c, c, c, np.full_like(c, 255)]))


out = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
sc = float(sys.argv[6])
tiles = []
for p in sys.argv[7:]:
    im = Image.open(p).convert("RGBA").crop((x0, y0, x1, y1))
    bg = checker(im.width, im.height)
    bg.alpha_composite(im)
    tiles.append(bg.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS))
W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
sheet = Image.new("RGB", (W, tiles[0].height), (0, 0, 0))
x = 0
for t in tiles:
    sheet.paste(t.convert("RGB"), (x, 0))
    x += t.width + 8
sheet.save(out)
