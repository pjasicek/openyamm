"""Check that two RGBA PNGs have identical alpha and identical RGB wherever alpha > 0.
Usage: same_visible.py <a.png> <b.png> [<a2.png> <b2.png> ...]"""
import sys

import numpy as np
from PIL import Image

args = sys.argv[1:]
for a_path, b_path in zip(args[0::2], args[1::2]):
    a = np.asarray(Image.open(a_path).convert('RGBA'))
    b = np.asarray(Image.open(b_path).convert('RGBA'))
    if a.shape != b.shape:
        print('SHAPE DIFFERS', a_path, b_path, a.shape, b.shape)
        continue
    vis = a[..., 3] > 0
    same_alpha = (a[..., 3] == b[..., 3]).all()
    same_rgb = (a[..., :3][vis] == b[..., :3][vis]).all()
    print('OK' if same_alpha and same_rgb else 'DIFFERS', a_path.split('/')[-1], b_path.split('/')[-1],
          'alpha', same_alpha, 'visible rgb', same_rgb)
