"""Print HSV of master pixels at given points: python3 probe_colours.py <png> x,y [x,y ...] (7x7 median)."""
import sys, colorsys
import numpy as np
from PIL import Image

im = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float) / 255
for p in sys.argv[2:]:
    x, y = map(int, p.split(','))
    patch = im[y - 3:y + 4, x - 3:x + 4]
    rgb = np.median(patch[..., :3].reshape(-1, 3), 0)
    a = np.median(patch[..., 3])
    print(p, 'rgb', (rgb * 255).round().astype(int).tolist(), 'hsv', np.round(colorsys.rgb_to_hsv(*rgb), 3).tolist(),
          'alpha', round(a, 2))
