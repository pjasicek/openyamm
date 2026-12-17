"""Draw the base image's strong edges (red) over the new image's edges (cyan) for a box.

usage: python3 edge_overlay_r3.py <base.png> <new.png> <x0,y0,x1,y1> <scale> <out.png>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


def edges(path, box):
    a = np.asarray(Image.open(path).convert('RGBA')).astype(np.float32)
    lum = a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
    lum = ndimage.gaussian_filter(lum, 1.2)
    g = np.hypot(ndimage.sobel(lum, 0), ndimage.sobel(lum, 1))
    g[a[..., 3] < 128] = 0
    x0, y0, x1, y1 = box
    g = g[y0:y1, x0:x1]
    return g / (np.percentile(g, 99) + 1e-6)


def main():
    base, new, boxs, scale, out = sys.argv[1:6]
    box = tuple(int(v) for v in boxs.split(','))
    eb = np.clip(edges(base, box), 0, 1)
    en = np.clip(edges(new, box), 0, 1)
    rgb = np.zeros(eb.shape + (3,), np.float32)
    rgb[..., 0] = eb
    rgb[..., 1] = en
    rgb[..., 2] = en
    im = Image.fromarray((rgb * 255).astype(np.uint8))
    s = float(scale)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im.save(out)


main()
