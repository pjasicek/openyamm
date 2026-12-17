"""Base and tiers side by side for one view crop, over grey, with a red grid every 50 px (canvas coordinates).

usage: python3 side_by_side.py <out.png> <view> x0 y0 x1 y1 <base.png> <tier.png>...
"""
import sys
from PIL import Image, ImageDraw

out = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
paths = sys.argv[7:]
tiles = []
for p in paths:
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    d = ImageDraw.Draw(bg)
    for x in range((x0 // 50) * 50, x1, 50):
        d.line([(x, y0), (x, y1)], fill=(255, 0, 0, 255), width=1)
    for y in range((y0 // 50) * 50, y1, 50):
        d.line([(x0, y), (x1, y)], fill=(255, 0, 0, 255), width=1)
    tiles.append(bg.convert('RGB').crop((x0, y0, x1, y1)))
w = x1 - x0
h = y1 - y0
sheet = Image.new('RGB', (len(tiles) * (w + 6), h), (0, 0, 0))
for i, t in enumerate(tiles):
    sheet.paste(t, (i * (w + 6), 0))
sheet.save(out)
