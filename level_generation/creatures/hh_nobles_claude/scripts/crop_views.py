"""Crop rendered views to one common alpha bbox (union over views) and pad to a square canvas.
Usage: crop_views.py <prefix> <size> view..."""
import sys
import numpy as np
from PIL import Image
prefix, size, views = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = {v: Image.open(f'{prefix}_{v}.png').convert('RGBA') for v in views}
for v, im in ims.items():
    a = np.array(im)[..., 3] > 8
    ys, xs = np.nonzero(a)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    side = int(max(y1 - y0, x1 - x0) * 1.08)
    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    crop = im.crop((cx - side // 2, cy - side // 2, cx - side // 2 + side, cy - side // 2 + side))
    crop.resize((size, size), Image.LANCZOS).save(f'{prefix}_{v}_sq.png')
    print(v, (x1 - x0, y1 - y0))
