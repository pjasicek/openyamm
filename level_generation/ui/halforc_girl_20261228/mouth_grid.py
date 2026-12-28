"""usage: python mouth_grid.py <out.png> <painting> <x0,y0,x1,y1>

A mouth enlarged under a grid of master pixels, to read off the outline for MOUTHS in teeth.py.
"""
import sys

from PIL import Image, ImageDraw

out, path, box = sys.argv[1:4]
x0, y0, x1, y1 = (int(v) for v in box.split(','))
S = 1500 // (x1 - x0)
picture = Image.open(path).convert('RGB').resize((708, 948), Image.LANCZOS).crop((x0, y0, x1, y1))
picture = picture.resize((picture.width * S, picture.height * S), Image.LANCZOS)
draw = ImageDraw.Draw(picture)
for x in range(-(-x0 // 10) * 10, x1, 10):
    draw.line([((x - x0) * S, 0), ((x - x0) * S, picture.height)], fill=(0, 255, 255) if x % 50 == 0 else (0, 110, 110))
    draw.text(((x - x0) * S + 2, 0), str(x), fill=(255, 255, 255))
for y in range(-(-y0 // 10) * 10, y1, 10):
    draw.line([(0, (y - y0) * S), (picture.width, (y - y0) * S)], fill=(0, 255, 255) if y % 50 == 0 else (0, 110, 110))
    draw.text((2, (y - y0) * S + 1), str(y), fill=(255, 255, 255))
picture.save(out)
