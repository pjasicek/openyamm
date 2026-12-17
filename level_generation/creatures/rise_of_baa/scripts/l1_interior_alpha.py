"""Alpha percentiles inside a figure (alpha >= 128, eroded by 6 px): is the body itself partly see-through?

Usage: l1_interior_alpha.py png...
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

for path in sys.argv[1:]:
    a = np.asarray(Image.open(path).convert("RGBA"))[..., 3]
    inner = ndimage.binary_erosion(a >= 128, iterations=6)
    vals = a[inner]
    pct = np.percentile(vals, [0, 1, 5, 50]).astype(int).tolist()
    print(f"{path.split('/')[-1]}: interior {int(inner.sum())} px, alpha min/p1/p5/median {pct}, "
          f"under 255: {int((vals < 255).sum())}, under 250: {int((vals < 250).sum())}")
