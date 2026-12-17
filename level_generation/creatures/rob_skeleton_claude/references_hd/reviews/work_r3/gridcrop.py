import sys
from PIL import Image, ImageDraw
# usage: gridcrop.py out.png scale step x0 y0 x1 y1 img... ; stacked vertically, grid every step px,
# bright line every 5 steps, with the original coordinate written at bright lines.
out = sys.argv[1]
s = int(sys.argv[2])
step = int(sys.argv[3])
x0, y0, x1, y1 = (int(v) for v in sys.argv[4:8])
ims = []
for p in sys.argv[8:]:
    im = Image.open(p).convert('RGBA').crop((x0, y0, x1, y1))
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    im = bg.convert('RGB').resize(((x1 - x0) * s, (y1 - y0) * s), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for yy in range(y0 - y0 % step, y1, step):
        if yy < y0:
            continue
        hi = yy % (step * 5) == 0
        d.line([(0, (yy - y0) * s), (im.width, (yy - y0) * s)], fill=(0, 255, 255) if hi else (0, 110, 110))
        if hi:
            d.text((2, (yy - y0) * s + 1), str(yy), fill=(255, 255, 0))
    for xx in range(x0 - x0 % step, x1, step):
        if xx < x0:
            continue
        hi = xx % (step * 5) == 0
        d.line([((xx - x0) * s, 0), ((xx - x0) * s, im.height)], fill=(0, 255, 255) if hi else (0, 110, 110))
        if hi:
            d.text(((xx - x0) * s + 2, 2), str(xx), fill=(255, 255, 0))
    ims.append(im)
H = sum(i.height for i in ims) + 8 * (len(ims) - 1)
sheet = Image.new('RGB', (ims[0].width, H), (40, 40, 40))
y = 0
for i in ims:
    sheet.paste(i, (0, y))
    y += i.height + 8
sheet.save(out)
