"""Alpha histogram buckets for given PNGs."""
import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGBA'))[..., 3]
    buckets = [(0, 0), (1, 63), (64, 191), (192, 239), (240, 254), (255, 255)]
    s = ' '.join(f'{lo}-{hi}:{int(((a >= lo) & (a <= hi)).sum())}' for lo, hi in buckets)
    print(p.split('creatures/')[-1], s)
