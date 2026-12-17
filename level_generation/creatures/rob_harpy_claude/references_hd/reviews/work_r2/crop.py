"""crop.py <out.png> <height> <x0,y0,x1,y1> <img> [<img> ...]: same box from each image, side by side on grey."""
import sys
from PIL import Image

out, h, box = sys.argv[1], int(sys.argv[2]), [int(v) for v in sys.argv[3].split(',')]
ims = []
for p in sys.argv[4:]:
    im = Image.open(p).convert('RGBA').crop(box)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    im = bg.convert('RGB')
    ims.append(im.resize((int(im.width * h / im.height), h), Image.LANCZOS))
w = sum(i.width for i in ims) + 6 * (len(ims) - 1)
o = Image.new('RGB', (w, h), (30, 30, 30))
x = 0
for i in ims:
    o.paste(i, (x, 0))
    x += i.width + 6
o.save(out)
