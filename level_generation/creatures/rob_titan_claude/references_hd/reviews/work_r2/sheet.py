"""Compose images side by side on a mid-grey background.

usage: sheet.py OUT HEIGHT [--crop x0,y0,x1,y1] [--bg r,g,b] IMG [IMG ...]
Each image is optionally cropped (same box for all), scaled to HEIGHT and pasted on bg.
"""
import sys
from PIL import Image

args = sys.argv[1:]
out = args.pop(0)
height = int(args.pop(0))
crop = None
bg = (128, 128, 128)
imgs = []
while args:
    a = args.pop(0)
    if a == '--crop':
        crop = tuple(int(v) for v in args.pop(0).split(','))
    elif a == '--bg':
        bg = tuple(int(v) for v in args.pop(0).split(','))
    else:
        imgs.append(a)

tiles = []
for p in imgs:
    im = Image.open(p).convert('RGBA')
    if crop:
        im = im.crop(crop)
    w = max(1, round(im.width * height / im.height))
    resample = Image.NEAREST if im.height < height / 2 else Image.LANCZOS
    im = im.resize((w, height), resample)
    tile = Image.new('RGBA', im.size, bg + (255,))
    tile.alpha_composite(im)
    tiles.append(tile)

W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
sheet = Image.new('RGB', (W, height), (40, 40, 40))
x = 0
for t in tiles:
    sheet.paste(t.convert('RGB'), (x, 0))
    x += t.width + 8
sheet.save(out)
print(out, sheet.size)
