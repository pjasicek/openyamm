"""crop.py out.png scale x0 y0 x1 y1 img1 [img2 ...]: same crop of each image on grey, side by side."""
import sys

from PIL import Image

out = sys.argv[1]
scale = float(sys.argv[2])
box = tuple(int(v) for v in sys.argv[3:7])
paths = sys.argv[7:]
cells = []
for p in paths:
    im = Image.open(p).convert('RGBA').crop(box)
    bg = Image.new('RGBA', im.size, (110, 110, 110, 255))
    bg.alpha_composite(im)
    c = bg.convert('RGB')
    if scale != 1.0:
        c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    cells.append(c)
w = sum(c.width for c in cells) + 6 * (len(cells) - 1)
h = max(c.height for c in cells)
s = Image.new('RGB', (w, h), (0, 0, 0))
x = 0
for c in cells:
    s.paste(c, (x, 0))
    x += c.width + 6
s.save(out)
