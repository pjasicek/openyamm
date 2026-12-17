"""Alpha bounding-box height (px) of native standing frames. Usage: native_height.py <png> [...]"""
import sys
import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGBA'))[..., 3]
    ys = np.where(a.max(1) > 0)[0]
    xs = np.where(a.max(0) > 0)[0]
    print(p.rsplit('/', 1)[-1], 'h', ys.max() - ys.min() + 1, 'w', xs.max() - xs.min() + 1, 'canvas', a.shape)
