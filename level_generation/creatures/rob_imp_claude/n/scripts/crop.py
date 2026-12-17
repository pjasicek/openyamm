"""Crop rows of a tall sheet. Args: <in png> <out png> <y0> <y1> [scale]"""
import sys
from PIL import Image
im = Image.open(sys.argv[1])
y0, y1 = int(sys.argv[3]), int(sys.argv[4])
c = im.crop((0, y0, im.width, min(y1, im.height)))
s = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
if s != 1.0:
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
c.save(sys.argv[2]); print('CROP', sys.argv[2], c.size)
