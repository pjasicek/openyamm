"""Count changed texels between two images of the same size, and the texels whose G channel rose above 200.

Usage: img_diff_count.py <a.png> <b.png> [threshold]"""
import sys

import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert('RGBA'), np.int16)
b = np.asarray(Image.open(sys.argv[2]).convert('RGBA'), np.int16)
thr = int(sys.argv[3]) if len(sys.argv) > 3 else 8
changed = (np.abs(a - b).max(-1) > thr).sum()
g_up = ((b[..., 1] > 200) & (a[..., 1] <= 200)).sum()
print(f'DIFF {sys.argv[2].rsplit("/", 1)[-1]} size {a.shape[1]}x{a.shape[0]} changed {changed} green_up {g_up}')
