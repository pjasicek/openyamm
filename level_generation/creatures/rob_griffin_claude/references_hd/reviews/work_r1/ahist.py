import sys
import numpy as np
from PIL import Image

for f in sys.argv[1:]:
    a = np.array(Image.open(f).convert('RGBA'))[..., 3]
    vals, counts = np.unique(a, return_counts=True)
    top = sorted(zip(counts, vals), reverse=True)[:5]
    print(f.split('creatures/')[-1], 'max', a.max(), 'top', [(int(v), int(c)) for c, v in top],
          'mid(10..245)', int(((a > 10) & (a < 245)).sum()))
