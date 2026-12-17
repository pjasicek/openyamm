"""usage: crop.py <out.png> <scale> <x0> <y0> <x1> <y1> <img1> [<img2> ...]  side by side crops on grey"""
import sys

from PIL import Image

out, scale = sys.argv[1], float(sys.argv[2])
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
ims = []
for p in sys.argv[7:]:
    im = Image.open(p).convert('RGBA').crop((x0, y0, x1, y1))
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    ims.append(bg.convert('RGB').resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS))
w = sum(i.width for i in ims) + 10 * (len(ims) - 1)
sheet = Image.new('RGB', (w, ims[0].height), (255, 255, 255))
x = 0
for i in ims:
    sheet.paste(i, (x, 0))
    x += i.width + 10
sheet.save(out)
