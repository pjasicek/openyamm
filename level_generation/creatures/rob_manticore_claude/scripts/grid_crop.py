"""Zoomed crop of a texture with a labelled pixel grid, to place hand masks. Usage: grid_crop.py <png> <x0> <y0> <w> <h>
<zoom> <out png> [step]"""
import sys

from PIL import Image, ImageDraw

src, x0, y0, w, h, z, out = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7]
step = int(sys.argv[8]) if len(sys.argv) > 8 else 10
im = Image.open(src).convert('RGB').crop((x0, y0, x0 + w, y0 + h)).resize((w * z, h * z), Image.NEAREST)
d = ImageDraw.Draw(im)
for x in range(x0 - x0 % step, x0 + w, step):
    if x < x0:
        continue
    major = x % (step * 5) == 0
    d.line([((x - x0) * z, 0), ((x - x0) * z, h * z)], fill=(0, 255, 255) if major else (120, 200, 200), width=1)
    if major:
        d.text(((x - x0) * z + 2, 2), str(x), fill=(0, 0, 255))
for y in range(y0 - y0 % step, y0 + h, step):
    if y < y0:
        continue
    major = y % (step * 5) == 0
    d.line([(0, (y - y0) * z), (w * z, (y - y0) * z)], fill=(0, 255, 255) if major else (120, 200, 200), width=1)
    if major:
        d.text((2, (y - y0) * z + 2), str(y), fill=(0, 0, 255))
im.save(out)
