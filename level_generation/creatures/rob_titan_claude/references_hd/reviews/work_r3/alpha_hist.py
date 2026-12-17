import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    im = Image.open(p)
    a = np.array(im.convert('RGBA'))[..., 3]
    vals, counts = np.unique(a, return_counts=True)
    top = sorted(zip(counts, vals), reverse=True)[:5]
    print(p.split('creatures/')[-1], im.mode, 'top alpha (count,val):', [(int(c), int(v)) for c, v in top],
          'n255', int((a == 255).sum()))
