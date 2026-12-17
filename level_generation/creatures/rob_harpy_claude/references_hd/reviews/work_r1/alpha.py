import sys
import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA'))[..., 3]
    vals, cnt = np.unique(a, return_counts=True)
    top = sorted(zip(cnt, vals), reverse=True)[:5]
    print(p.split('creatures/')[-1], 'alpha top', [(int(v), int(c)) for c, v in top], 'n_unique', len(vals))
