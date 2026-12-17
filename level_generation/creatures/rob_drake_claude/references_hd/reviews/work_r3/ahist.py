import sys

import numpy as np
from PIL import Image

# ahist.py img...: alpha histogram buckets and where semi alpha lies
for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA'))[..., 3]
    buckets = [0, 1, 8, 32, 128, 224, 255, 256]
    h = np.histogram(a, bins=buckets)[0]
    semi = (a > 0) & (a < 255)
    # distance of semi px from opaque core: count semi px with alpha<32
    print(p.split('/')[-2:], dict(zip([f'{buckets[i]}-{buckets[i + 1] - 1}' for i in range(len(h))], h.tolist())))
