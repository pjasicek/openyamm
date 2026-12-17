"""Paste given PNGs side by side on grey at full size, optional crop box x0,y0,x1,y1 applied to each.

Usage: python3 pair.py <out.png> [--crop x0,y0,x1,y1] [--scale f] <in1.png> <in2.png> ...
"""
import sys

from PIL import Image

args = sys.argv[1:]
out = args.pop(0)
crop = None
scale = 1.0
while args and args[0].startswith('--'):
    k = args.pop(0)
    v = args.pop(0)
    if k == '--crop':
        crop = tuple(int(x) for x in v.split(','))
    elif k == '--scale':
        scale = float(v)
ims = []
for p in args:
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    im = Image.alpha_composite(bg, im).convert('RGB')
    if crop:
        im = im.crop(crop)
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    ims.append(im)
W = sum(i.width for i in ims) + 4 * (len(ims) - 1)
H = max(i.height for i in ims)
o = Image.new('RGB', (W, H), (40, 40, 40))
x = 0
for i in ims:
    o.paste(i, (x, 0))
    x += i.width + 4
o.save(out)
print(out, o.size)
