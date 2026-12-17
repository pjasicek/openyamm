#!/usr/bin/env python3
"""Lane B3: median sRGB colour and HSV of the texels inside an HSV box in two images (a master or shot against a
paint or another shot), to set a region's mid against its reference. Transparent pixels and the viewer background
(#595c60 +- 24) are ignored.
Usage: b3_hue_compare.py <hue lo> <hue hi> <sat lo> <sat hi> <val lo> <val hi> <image> [<image> ...]"""
import sys

import numpy as np
from PIL import Image

hlo, hhi, slo, shi, vlo, vhi = map(float, sys.argv[1:7])
for path in sys.argv[7:]:
    im = Image.open(path).convert('RGBA')
    rgb = np.asarray(im.convert('RGB')).reshape(-1, 3)
    a = np.asarray(im)[..., 3].reshape(-1) > 0
    bg = np.abs(rgb.astype(int) - [0x59, 0x5c, 0x60]).max(1) <= 24
    hsv = np.asarray(im.convert('RGB').convert('HSV')).reshape(-1, 3) / 255.0
    h = hsv[:, 0] * 360
    box = (h >= hlo) & (h <= hhi) & (hsv[:, 1] >= slo) & (hsv[:, 1] <= shi) & (hsv[:, 2] >= vlo) & (hsv[:, 2] <= vhi)
    sel = box & a & ~bg
    med = np.median(rgb[sel], 0).astype(int) if sel.any() else [0, 0, 0]
    print(f'{path}: {sel.mean() * 100:.1f} % in box, median #{med[0]:02x}{med[1]:02x}{med[2]:02x}, '
          f'HSV median {np.median(h[sel]):.0f} {np.median(hsv[sel, 1]):.2f} {np.median(hsv[sel, 2]):.2f}')
