import sys
from PIL import Image

# usage: side_by_side.py out x0 y0 x1 y1 scale img1 img2 [img3...]; alpha composited on magenta
out, x0, y0, x1, y1, scale = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6])
ims = []
for p in sys.argv[7:]:
    im = Image.open(p).convert('RGBA').crop((x0, y0, x1, y1))
    bg = Image.new('RGBA', im.size, (255, 0, 255, 255))
    bg.alpha_composite(im)
    bg = bg.convert('RGB').resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    ims.append(bg)
W = sum(i.width for i in ims) + 8 * (len(ims) - 1)
sheet = Image.new('RGB', (W, ims[0].height), (0, 0, 0))
x = 0
for i in ims:
    sheet.paste(i, (x, 0))
    x += i.width + 8
sheet.save(out)
