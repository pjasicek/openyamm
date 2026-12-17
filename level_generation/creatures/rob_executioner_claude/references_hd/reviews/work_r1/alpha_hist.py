"""Alpha histogram inside body. Usage: python3 alpha_hist.py <png>..."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGBA'))[..., 3].astype(int)
    body = a > 128
    body = ndimage.binary_fill_holes(body)
    core = ndimage.binary_erosion(body, iterations=4)
    vals = a[core]
    holes = (core & (a < 200)).sum()
    print(p.split('/references_hd/')[-1], 'max', a.max(), 'core pct<240', round((vals < 240).mean(), 4),
          'core min', vals.min(), 'p1', np.percentile(vals, 1), 'median', np.median(vals),
          'core holes(a<200)', holes)
