import sys
from PIL import Image

# usage: crop.py <out> <scale> <img> x0 y0 x1 y1 [<img> x0 y0 x1 y1 ...]
out = sys.argv[1]
scale = float(sys.argv[2])
args = sys.argv[3:]
tiles = []
for i in range(0, len(args), 5):
    p = args[i]
    box = tuple(int(v) for v in args[i + 1:i + 5])
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    c = bg.convert('RGB').crop(box)
    c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    tiles.append(c)
W = sum(t.width for t in tiles) + 10 * (len(tiles) - 1)
H = max(t.height for t in tiles)
sheet = Image.new('RGB', (W, H), (40, 40, 40))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 10
sheet.save(out)
