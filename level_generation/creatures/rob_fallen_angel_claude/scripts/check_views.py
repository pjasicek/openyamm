"""Upload view check: per image the count of pixels with 0 < alpha < 16 and of clear pixels with non-zero RGB.
Usage: check_views.py <png> ..."""
import sys
import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGBA'))
    al = a[..., 3]
    print(p.rsplit('/', 1)[-1], a.shape, 'faint', int(((al > 0) & (al < 16)).sum()),
          'clear_rgb', int(((al == 0) & (a[..., :3].max(-1) > 0)).sum()))
