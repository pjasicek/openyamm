"""Best (dx, dy) shift aligning a tier image's luminance edges to the base inside a box.

Usage: python3 feature_shift.py <base.png> <x0,y0,x1,y1> <tier1.png> [tier2.png ...]
Positive dy means the tier's features sit lower than the base's.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter


def edges(p, box):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    g = Image.alpha_composite(bg, im).convert('L').filter(ImageFilter.GaussianBlur(2))
    a = np.asarray(g).astype(np.float32)
    gx = np.zeros_like(a)
    gy = np.zeros_like(a)
    gx[:, 1:-1] = a[:, 2:] - a[:, :-2]
    gy[1:-1, :] = a[2:, :] - a[:-2, :]
    e = np.hypot(gx, gy)
    return e


base = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2].split(','))
eb = edges(base, None)[y0:y1, x0:x1]
eb = (eb - eb.mean()) / (eb.std() + 1e-6)
R = 30
for p in sys.argv[3:]:
    et = edges(p, None)
    best = None
    for dy in range(-R, R + 1, 1):
        for dx in range(-R, R + 1, 2):
            t = et[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
            t = (t - t.mean()) / (t.std() + 1e-6)
            c = float((eb * t).mean())
            if best is None or c > best[0]:
                best = (c, dx, dy)
    t0 = et[y0:y1, x0:x1]
    t0 = (t0 - t0.mean()) / (t0.std() + 1e-6)
    print(p.split('creatures/')[-1], 'best corr %.3f at dx %d dy %d; corr at 0,0 %.3f' % (
        best[0], best[1], best[2], float((eb * t0).mean())))
