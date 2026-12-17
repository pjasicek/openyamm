"""Side-by-side strip of PNGs, each scaled to a common height, labelled with its file name.
Args: <out png> <height px> <png> [<png> ...]"""
import os
import sys
from PIL import Image, ImageDraw

out, h = sys.argv[1], int(sys.argv[2])
tiles = []
for p in sys.argv[3:]:
    im = Image.open(p).convert('RGB')
    im = im.resize((max(1, round(im.width * h / im.height)), h))
    ImageDraw.Draw(im).text((6, 4), os.path.basename(p), fill=(255, 255, 0))
    tiles.append(im)
W = sum(t.width for t in tiles) + 4 * (len(tiles) - 1)
s = Image.new('RGB', (W, h), (0, 0, 0))
x = 0
for t in tiles:
    s.paste(t, (x, 0))
    x += t.width + 4
s.save(out)
print(out, s.size)
