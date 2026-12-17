import sys
from PIL import Image
# usage: crop.py out.png scale x0 y0 x1 y1 img1 [img2 ...]  (side by side, on grey)
out = sys.argv[1]
s = float(sys.argv[2])
box = tuple(int(v) for v in sys.argv[3:7])
ims = []
for p in sys.argv[7:]:
    im = Image.open(p).convert('RGBA').crop(box)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    im = bg.convert('RGB')
    ims.append(im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS))
W = sum(i.width for i in ims) + 8 * (len(ims) - 1)
sheet = Image.new('RGB', (W, ims[0].height), (40, 40, 40))
x = 0
for i in ims:
    sheet.paste(i, (x, 0))
    x += i.width + 8
sheet.save(out)
