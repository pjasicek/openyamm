"""Crop a region of an RGBA image onto grey, scaled. Usage: crop.py <in> <out> <x0> <y0> <x1> <y1> [scale]"""
import sys
from PIL import Image

src, out = sys.argv[1:3]
x0, y0, x1, y1 = map(int, sys.argv[3:7])
sc = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
im = Image.open(src).convert('RGBA').crop((x0, y0, x1, y1))
bg = Image.new('RGBA', im.size, (110, 115, 125, 255))
bg.alpha_composite(im)
bg = bg.convert('RGB')
if sc != 1.0:
    bg = bg.resize((int(bg.width * sc), int(bg.height * sc)), Image.LANCZOS)
bg.save(out)
print(Image.open(src).size)
