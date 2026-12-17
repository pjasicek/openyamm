import sys

import numpy as np
from PIL import Image

# warm.py img...: share of opaque px that read as lit lava (warm and bright) at two strengths
for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA')).astype(float)
    rgb = a[..., :3][a[..., 3] > 200]
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    warm = (r > 110) & (r > 1.6 * g) & (r > 2.0 * b)
    hot = (r > 200) & (g > 110) & (b < 100)
    print('/'.join(p.split('/')[-3:]), f'warm {warm.mean():.0%} hot {hot.mean():.0%}')
