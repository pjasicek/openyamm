"""Crop and upscale: python3 crop.py <in> <out> x0 y0 x1 y1 scale"""
import sys

from PIL import Image

im = Image.open(sys.argv[1]).convert('RGBA')
x0, y0, x1, y1, s = [int(v) for v in sys.argv[3:8]]
c = im.crop((x0, y0, x1, y1))
c = c.resize((c.size[0] * s, c.size[1] * s), Image.NEAREST)
bg = Image.new('RGBA', c.size, (128, 128, 128, 255))
bg.alpha_composite(c)
bg.convert('RGB').save(sys.argv[2])
