"""Reviewer 2: alpha histogram summary for each master and its base."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGBA'))[..., 3]
    nz = a[a > 0]
    print(Path(p).parent.name, Path(p).name, 'max', a.max(), 'min>0', nz.min(),
          'frac>=250', round(float((nz >= 250).sum() / nz.size), 4),
          'frac<128 of nz', round(float((nz < 128).sum() / nz.size), 4))
