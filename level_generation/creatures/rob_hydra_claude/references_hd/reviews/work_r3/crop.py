import sys
import numpy as np
from PIL import Image

# usage: crop.py out.png scale x0 y0 x1 y1 img1 [img2 ...]  (composited on mid grey, side by side)
out = sys.argv[1]
scale = int(sys.argv[2])
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
tiles = []
for p in sys.argv[7:]:
    im = Image.open(p).convert('RGBA').crop((x0, y0, x1, y1))
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    tiles.append(bg.convert('RGB').resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST))
w = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
sheet = Image.new('RGB', (w, tiles[0].height), (255, 0, 255))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 8
sheet.save(out)
