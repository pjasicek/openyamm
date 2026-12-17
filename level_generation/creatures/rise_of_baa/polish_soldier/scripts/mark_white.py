#!/usr/bin/env python3
"""Mark near-white texels of a base colour magenta inside a UV box, list their groups (UV bbox, size).
Usage: mark_white.py <base png> <x0,y0,x1,y1> <out png>"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float) / 255
b = [float(v) for v in sys.argv[2].split(',')]
S = im.shape[0]
mx, mn = im.max(-1), im.min(-1)
white = (mx > 0.8) & ((mx - mn) / np.maximum(mx, 1e-4) < 0.2)
box = np.zeros(white.shape, bool)
box[int(b[1] * S):int(b[3] * S), int(b[0] * S):int(b[2] * S)] = True
white &= box
lab, n = ndimage.label(ndimage.binary_dilation(white, iterations=1))
sizes = np.bincount(lab[white], minlength=n + 1)
for k in np.argsort(sizes)[::-1][:12]:
    if k == 0 or sizes[k] < 10:
        continue
    ys, xs = np.nonzero((lab == k) & white)
    print('white %5d u %.4f-%.4f v %.4f-%.4f' % (sizes[k], xs.min() / S, xs.max() / S, ys.min() / S, ys.max() / S))
vis = (im * 255).astype(np.uint8)
vis[white] = (255, 0, 255)
c = vis[int(b[1] * S):int(b[3] * S), int(b[0] * S):int(b[2] * S)]
Image.fromarray(c).save(sys.argv[3])
