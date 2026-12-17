"""Crop a region of an image, optionally scale, save. usage: crop.py <in> <out> x0 y0 x1 y1 [scale] [bg]"""
import sys

from PIL import Image

im = Image.open(sys.argv[1]).convert("RGBA")
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
s = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
c = im.crop((x0, y0, x1, y1))
if s != 1.0:
    c = c.resize((int(c.size[0] * s), int(c.size[1] * s)), Image.LANCZOS)
bg = Image.new("RGBA", c.size, (128, 128, 128, 255) if len(sys.argv) <= 8 else (255, 0, 255, 255))
Image.alpha_composite(bg, c).convert("RGB").save(sys.argv[2])
