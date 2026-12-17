"""Measure a native Maestro frame: opaque bbox, per-row opaque spans every N rows, and an upscaled copy with a
10 px grid for reading. Usage: native_measure.py <png> <out png> [scale] [step]"""
import sys
import numpy as np
from PIL import Image, ImageDraw

src, out = sys.argv[1:3]
scale = int(sys.argv[3]) if len(sys.argv) > 3 else 4
step = int(sys.argv[4]) if len(sys.argv) > 4 else 10
im = Image.open(src).convert('RGBA')
a = np.array(im)[..., 3] > 0
ys, xs = np.where(a)
print('size', im.size, 'bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
for y in range(ys.min(), ys.max() + 1, step):
    row = np.where(a[y])[0]
    if len(row):
        runs = np.split(row, np.where(np.diff(row) > 1)[0] + 1)
        print('row', y, [(int(r[0]), int(r[-1])) for r in runs])
big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
bg = Image.new('RGBA', big.size, (150, 150, 150, 255))
bg.alpha_composite(big)
d = ImageDraw.Draw(bg)
for x in range(0, im.width, step):
    d.line([(x * scale, 0), (x * scale, big.height)], fill=(255, 0, 0, 90) if x % 50 else (255, 0, 0, 200))
for y in range(0, im.height, step):
    d.line([(0, y * scale), (big.width, y * scale)], fill=(0, 0, 255, 90) if y % 50 else (0, 0, 255, 200))
bg.convert('RGB').save(out)
