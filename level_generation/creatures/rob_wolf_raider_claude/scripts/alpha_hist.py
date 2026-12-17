"""Alpha histogram of a PNG in bands (0, 1-15, 16-63, 64-191, 192-253, 254, 255). Args: <png> [...]"""
import sys
import numpy as np
from PIL import Image

edges = [(0, 0), (1, 15), (16, 63), (64, 191), (192, 253), (254, 254), (255, 255)]
for p in sys.argv[1:]:
    al = np.array(Image.open(p).convert('RGBA'))[:, :, 3]
    parts = [f'{lo}-{hi}:{((al >= lo) & (al <= hi)).mean():.3f}' for lo, hi in edges]
    print(p.split('/')[-1], 'max', al.max(), ' '.join(parts))
