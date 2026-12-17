"""Alpha histogram buckets and top-edge check for masters and bases. usage: r1_alpha.py <png>..."""
import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert("RGBA"))[:, :, 3]
    n = a.size
    b = [(a == 0).sum(), ((a >= 1) & (a <= 8)).sum(), ((a > 8) & (a < 128)).sum(), ((a >= 128) & (a < 255)).sum(),
         (a == 255).sum()]
    rows = np.nonzero((a > 127).any(axis=1))[0]
    top_row_opaque = int((a[0] > 127).sum())
    print(f"{p.split('creatures/')[-1]:70s} a0 {b[0]/n*100:5.1f} a1-8 {b[1]/n*100:5.1f} a9-127 {b[2]/n*100:5.2f} "
          f"a128-254 {b[3]/n*100:5.2f} a255 {b[4]/n*100:5.1f} top {rows.min()} bottom {rows.max()} "
          f"row0_opaque {top_row_opaque}")
