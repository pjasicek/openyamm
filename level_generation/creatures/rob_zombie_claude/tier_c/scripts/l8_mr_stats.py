"""L8 review probe: metallic / roughness stats of tier C's texture sets (glTF: G roughness, B metallic).
usage: l8_mr_stats.py <metal_rough.png> [...]"""
import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
    g, b = a[..., 1], a[..., 2]
    used = (a.sum(-1) > 0.01)
    print(p.rsplit('/', 1)[-1], a.shape[:2],
          'rough p10/50/90', np.percentile(g[used], [10, 50, 90]).round(2),
          'metal p50/90/99', np.percentile(b[used], [50, 90, 99]).round(2),
          'metal>0.5 share', round(float((b[used] > 0.5).mean()), 3))
