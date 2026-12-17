"""Crop a box from a PNG and enlarge it (nearest) for reading. Usage: crop_zoom.py <in> <out> x0 y0 x1 y1 [factor]"""
import sys

from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
k = int(sys.argv[7]) if len(sys.argv) > 7 else 4
im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1))
im.resize((im.width * k, im.height * k), Image.NEAREST).save(dst)
print('CROP', dst, im.size)
