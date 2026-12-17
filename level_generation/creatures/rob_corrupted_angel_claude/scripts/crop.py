"""Crop a rectangle of an image (for reading a part of a wide sheet), optionally scaled.

    crop.py <in.png> <out.png> x0,y0,x1,y1 [scale]"""
import sys

from PIL import Image

im = Image.open(sys.argv[1])
box = tuple(int(v) for v in sys.argv[3].split(','))
c = im.crop(box)
if len(sys.argv) > 4:
    s = float(sys.argv[4])
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
c.save(sys.argv[2])
print('WROTE', sys.argv[2], c.size)
