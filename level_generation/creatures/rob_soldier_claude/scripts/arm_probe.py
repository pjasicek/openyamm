"""Sleeve components (blue cloth or white stripe, alpha >= 128) in rows 420-560 of each master: box, centroid,
principal direction, and for the front the grey ring's box and centroid.

Usage: arm_probe.py <png>..."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

for p in sys.argv[1:]:
    im = np.asarray(Image.open(p).convert('RGBA')).astype(int)
    rgb, a = im[..., :3], im[..., 3]
    sleeve = ((rgb[..., 2] > rgb[..., 0] + 30) | (rgb.min(2) > 150) & (rgb[..., 2] >= rgb[..., 0])) & (a >= 128)
    m = np.zeros_like(sleeve); m[420:560] = sleeve[420:560]
    m = ndimage.binary_opening(m, iterations=2)
    lab, n = ndimage.label(m)
    print(p)
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if len(ys) < 1500:
            continue
        c = np.array([xs.mean(), ys.mean()])
        cov = np.cov(np.vstack([xs - c[0], ys - c[1]]))
        e = np.linalg.eigh(cov)[1][:, 1]
        if e[1] > 0:
            e = -e
        print(f'  arm px {len(ys)} box x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()} centre {c.round(1).tolist()} '
              f'dir(up) {e.round(3).tolist()}')
