"""Mean/median colour (opaque pixels) and HSV of a box. usage: boxmean.py <img> x0 y0 x1 y1 [label]"""
import sys
import colorsys
import numpy as np
from PIL import Image

im = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
c = im[y0:y1, x0:x1]
m = c[..., 3] > 128
px = c[..., :3][m]
med = np.median(px, axis=0)
h, s, v = colorsys.rgb_to_hsv(*(med / 255))
print(sys.argv[6] if len(sys.argv) > 6 else '', 'n', len(px), 'median', med.astype(int), 'hsv', round(h * 360), round(s, 2),
      round(v, 2))
