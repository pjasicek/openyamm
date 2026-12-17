"""Alpha histogram summary and base bbox. Usage: r3_alpha.py <img>..."""
import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA'))[:, :, 3]
    vals, counts = np.unique(a, return_counts=True)
    top = sorted(zip(counts, vals), reverse=True)[:5]
    m = a > 127
    ys, xs = np.nonzero(m)
    inside = a[m]
    print(p.split('creatures/')[-1], 'top alpha values', [(int(v), int(c)) for c, v in top],
          'inside<250:', int((inside < 250).sum()), 'bbox', int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()),
          'row0 opaque px', int(m[0].sum()), 'row1', int(m[1].sum()))
