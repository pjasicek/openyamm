#!/usr/bin/env python3
"""Lane B3: share of an image's opaque/covered pixels inside a hue/saturation/value box (e.g. the earth elemental C's
lava: hue 0-50, sat > 0.5, val > 0.45), plus the median value. Usage: b3_hue_share.py <png> [hlo hhi smin vmin]"""
import sys

import numpy as np
from PIL import Image

path = sys.argv[1]
hlo, hhi, smin, vmin = (float(x) for x in sys.argv[2:6]) if len(sys.argv) > 5 else (0, 50, 0.5, 0.45)
im = Image.open(path).convert('RGBA')
a = np.asarray(im)[..., 3] > 200
hsv = np.asarray(im.convert('RGB').convert('HSV'), np.float64)
H, S, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
sel = a & (H >= hlo) & (H <= hhi) & (S > smin) & (V > vmin)
print(f'{path}: {100 * sel.sum() / max(a.sum(), 1):.1f} % in box, median value {np.median(V[a]) * 255:.0f}')
