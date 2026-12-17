#!/usr/bin/env python3
"""Lane L1, 2026-12-11: overlay check. Draws the edges (Sobel of luminance) of image B in red over image A, cropped and
scaled; for checking that painted features sit on a render's geometry.

    l1_overlay.py <out.png> <A.png> <B.png> [x0 y0 x1 y1] [scale] [edge threshold]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

out, pa, pb = sys.argv[1:4]
box = tuple(int(v) for v in sys.argv[4:8]) if len(sys.argv) >= 8 else None
scale = float(sys.argv[8]) if len(sys.argv) >= 9 else 1.0
thr = float(sys.argv[9]) if len(sys.argv) >= 10 else 40.0


def load(p):
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return np.asarray(bg.convert("RGB")).astype(np.float32)


a = load(pa)
b = load(pb)
if b.shape != a.shape:
    b = np.asarray(Image.fromarray(b.astype(np.uint8)).resize((a.shape[1], a.shape[0]), Image.LANCZOS)).astype(
        np.float32)
lum = ndimage.gaussian_filter(b.mean(-1), 1.2)
mag = np.hypot(ndimage.sobel(lum, 0), ndimage.sobel(lum, 1))
e = mag > thr
res = a.copy()
res[e] = (255, 30, 30)
im = Image.fromarray(res.astype(np.uint8))
if box:
    im = im.crop(box)
if scale != 1.0:
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
im.save(out)
print(out, im.size)
