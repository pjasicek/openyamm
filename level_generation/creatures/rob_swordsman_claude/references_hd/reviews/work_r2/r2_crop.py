"""Reviewer 2: crop regions from images onto grey, optional scale. Args: out scale img:x0,y0,x1,y1 ..."""
import sys

from PIL import Image

out = sys.argv[1]
scale = float(sys.argv[2])
tiles = []
for spec in sys.argv[3:]:
    path, box = spec.rsplit(':', 1)
    x0, y0, x1, y1 = (int(v) for v in box.split(','))
    im = Image.open(path).convert('RGBA').crop((x0, y0, x1, y1))
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    if scale != 1:
        bg = bg.resize((int(bg.width * scale), int(bg.height * scale)),
                       Image.NEAREST if scale > 1 else Image.LANCZOS)
    tiles.append(bg)
w = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
h = max(t.height for t in tiles)
sheet = Image.new('RGBA', (w, h), (40, 40, 40, 255))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 8
sheet.convert('RGB').save(out)
