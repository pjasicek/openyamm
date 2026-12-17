"""Zoom a region of an image with nearest neighbour: zoom.py <src> <dst> x0 y0 x1 y1 scale."""
import sys

from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
x0, y0, x1, y1, s = (int(v) for v in sys.argv[3:8])
im = Image.open(src).convert('RGBA').crop((x0, y0, x1, y1))
bg = Image.new('RGBA', im.size, (110, 110, 110, 255))
bg.alpha_composite(im)
bg.convert('RGB').resize((im.width * s, im.height * s), Image.NEAREST).save(dst)
