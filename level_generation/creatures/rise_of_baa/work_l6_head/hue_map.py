"""Probe: hue map of a head paint (hue 0-60 as a colour ramp, other hues grey), beside the paint, to see where face
skin and hair separate by hue. Usage: hue_map.py <png> <out png>"""
import sys

import numpy as np
from PIL import Image

im = Image.open(sys.argv[1]).convert('RGB').resize((768, 768))
h = np.asarray(im.convert('HSV'), np.float64)
hue = h[..., 0] * 360 / 255
out = np.full(hue.shape + (3,), 90, np.uint8)
bands = [(0, 10, (255, 0, 0)), (10, 20, (255, 140, 0)), (20, 25, (255, 255, 0)), (25, 30, (0, 220, 0)),
         (30, 35, (0, 200, 255)), (35, 45, (0, 0, 255)), (45, 60, (200, 0, 255))]
for lo, hi, c in bands:
    out[(hue >= lo) & (hue < hi) & (h[..., 1] > 30)] = c
s = Image.new('RGB', (1536, 768))
s.paste(im, (0, 0))
s.paste(Image.fromarray(out), (768, 0))
s.save(sys.argv[2])
