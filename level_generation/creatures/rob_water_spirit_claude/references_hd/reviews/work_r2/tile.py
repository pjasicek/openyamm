import sys
from PIL import Image

# usage: tile.py out x0 y0 x1 y1 img1 img2 ...
out = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
ims = [Image.open(p).convert('RGB').crop((x0, y0, x1, y1)) for p in sys.argv[6:]]
w = sum(i.width for i in ims) + 10 * (len(ims) - 1)
sheet = Image.new('RGB', (w, ims[0].height), (0, 0, 0))
x = 0
for i in ims:
    sheet.paste(i, (x, 0))
    x += i.width + 10
sheet.save(out)
