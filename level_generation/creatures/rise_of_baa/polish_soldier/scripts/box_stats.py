#!/usr/bin/env python3
"""Mean sRGB of images inside UV boxes. Usage: box_stats.py <x0,y0,x1,y1>[;<box>...] <img>..."""
import sys

import numpy as np
from PIL import Image

boxes = [[float(v) for v in b.split(',')] for b in sys.argv[1].split(';')]
for p in sys.argv[2:]:
    im = np.asarray(Image.open(p).convert('RGBA')).astype(float)
    h, w = im.shape[:2]
    out = []
    for b in boxes:
        c = im[int(b[1] * h):int(b[3] * h), int(b[0] * w):int(b[2] * w)]
        out.append('(' + ','.join('%.0f' % v for v in c.reshape(-1, 4).mean(0)) + ')')
    print(p.split('/')[-1], ' '.join(out))
