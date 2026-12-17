"""Median RGB and HSV value of opaque pixels for each given image.

Usage: python3 meancol.py <img> [<img> ...]
"""
import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA')).astype(float)
    m = a[..., 3] > 200
    rgb = a[..., :3][m]
    v = rgb.max(axis=1)
    print(p.split('creatures/')[-1], 'median RGB', np.median(rgb, axis=0).astype(int),
          'median V', int(np.median(v)), 'p25 V', int(np.percentile(v, 25)))
