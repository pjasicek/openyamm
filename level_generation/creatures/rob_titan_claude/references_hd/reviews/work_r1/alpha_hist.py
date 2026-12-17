"""Alpha histogram and edge reach for given PNGs."""
import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGBA'))[:, :, 3]
    h = [int(((a >= lo) & (a < hi)).sum()) for lo, hi in ((1, 32), (32, 128), (128, 224), (224, 255))]
    full = int((a == 255).sum())
    cols = np.where((a > 128).any(axis=0))[0]
    rws = np.where((a > 128).any(axis=1))[0]
    print(p.split('creatures/')[-1], 'a1-31,32-127,128-223,224-254:', h, 'a255:', full,
          'opaque x', cols.min(), cols.max(), 'y', rws.min(), rws.max())
