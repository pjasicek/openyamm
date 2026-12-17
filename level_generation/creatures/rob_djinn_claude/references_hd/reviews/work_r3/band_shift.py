"""Best integer shift of the new image's edges against the base's in one box (brute force, +-60 px).

usage: python3 band_shift.py <base.png> <new.png> <x0,y0,x1,y1>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


def edges(path):
    a = np.asarray(Image.open(path).convert('RGBA')).astype(np.float32)
    lum = a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
    lum = ndimage.gaussian_filter(lum, 2.0)
    g = np.hypot(ndimage.sobel(lum, 0), ndimage.sobel(lum, 1))
    return g


def main():
    base, new, boxs = sys.argv[1:4]
    x0, y0, x1, y1 = (int(v) for v in boxs.split(','))
    gb = edges(base)[y0:y1, x0:x1]
    gn_full = edges(new)
    gb = (gb - gb.mean()) / (gb.std() + 1e-6)
    best = None
    for dy in range(-60, 61, 2):
        for dx in range(-30, 31, 2):
            gn = gn_full[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
            gn = (gn - gn.mean()) / (gn.std() + 1e-6)
            c = float((gb * gn).mean())
            if best is None or c > best[0]:
                best = (c, dx, dy)
    g0 = gn_full[y0:y1, x0:x1]
    g0 = (g0 - g0.mean()) / (g0.std() + 1e-6)
    print('best corr %.3f at dx %d dy %d (new feature = base feature + shift); corr at 0: %.3f'
          % (best[0], best[1], best[2], float((gb * g0).mean())))


main()
