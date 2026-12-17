"""Side-by-side crops of master views on grey, with a y ruler every 50 px, for paint touch-ups.
Usage: master_crops.py <out.png> <x0> <y0> <x1> <y1> <scale> <png> [png ...]"""
import sys

from PIL import Image, ImageDraw

out, x0, y0, x1, y1, sc = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6])
tiles = []
for p in sys.argv[7:]:
    im = Image.open(p).convert('RGBA').crop((x0, y0, x1, y1))
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im)
    t = bg.convert('RGB').resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    d = ImageDraw.Draw(t)
    for y in range((y0 // 50 + 1) * 50, y1, 50):
        yy = (y - y0) * sc
        d.line([(0, yy), (8, yy)], fill=(255, 255, 0)); d.text((10, yy - 6), str(y), fill=(255, 255, 0))
    for x in range((x0 // 50 + 1) * 50, x1, 50):
        xx = (x - x0) * sc
        d.line([(xx, 0), (xx, 6)], fill=(0, 255, 255))
        if x % 100 == 0:
            d.text((xx + 2, 6), str(x), fill=(0, 255, 255))
    d.text((4, t.height - 14), p.split('/')[-2][-6:] + '/' + p.split('/')[-1], fill=(255, 255, 255))
    tiles.append(t)
W = sum(t.width for t in tiles) + 4 * (len(tiles) - 1)
sheet = Image.new('RGB', (W, max(t.height for t in tiles)), (40, 40, 40))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0)); x += t.width + 4
sheet.save(out)
