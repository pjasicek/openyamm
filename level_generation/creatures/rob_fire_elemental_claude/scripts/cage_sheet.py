"""Contact sheet of RGBA images over a dark grey and a checker-free mid grey, each scaled to a height, so alpha-blended
flame textures read as they render. Usage: cage_sheet.py <out png> <height> <img> [<img> ...]"""
import sys
from PIL import Image

out, h = sys.argv[1], int(sys.argv[2])
tiles = []
for p in sys.argv[3:]:
    im = Image.open(p).convert('RGBA')
    im = im.resize((max(1, im.width * h // im.height), h), Image.LANCZOS)
    for bg in ((40, 40, 46, 255), (110, 110, 116, 255)):
        t = Image.new('RGBA', im.size, bg); t.alpha_composite(im); tiles.append(t)
W = sum(t.width for t in tiles) + 6 * len(tiles)
sheet = Image.new('RGB', (W, h), (20, 20, 20)); x = 0
for t in tiles:
    sheet.paste(t.convert('RGB'), (x, 0)); x += t.width + 6
sheet.save(out); print(out, sheet.size)
