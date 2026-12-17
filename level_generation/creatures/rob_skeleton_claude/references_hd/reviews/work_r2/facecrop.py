"""facecrop.py <out> <x0,y0,x1,y1> <scale> <img>... : crops on grey with a 10 px grid (major every 50)."""
import sys
from PIL import Image, ImageDraw
out, box, sc = sys.argv[1], [int(v) for v in sys.argv[2].split(',')], float(sys.argv[3])
x0, y0, x1, y1 = box
tiles = []
for p in sys.argv[4:]:
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    c = bg.convert('RGB').crop(box).resize((int((x1 - x0) * sc), int((y1 - y0) * sc)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    for v in range(x0 - x0 % 10, x1, 10):
        if v % 50 == 0:
            d.line([((v - x0) * sc, 0), ((v - x0) * sc, c.height)], fill=(0, 255, 0) if v % 100 == 0 else (0, 140, 0))
    for v in range(y0 - y0 % 10, y1, 10):
        if v % 50 == 0:
            d.line([(0, (v - y0) * sc), (c.width, (v - y0) * sc)], fill=(0, 255, 0) if v % 100 == 0 else (0, 140, 0))
    tiles.append(c)
o = Image.new('RGB', (sum(t.width for t in tiles), tiles[0].height))
x = 0
for t in tiles:
    o.paste(t, (x, 0))
    x += t.width
o.save(out)
