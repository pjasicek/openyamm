"""Largest per-texel difference between a GLB's embedded image and a PNG on disk.
Usage: cmp_embedded.py <glb> <image index> <png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

a = np.asarray(Glb(sys.argv[1]).image(int(sys.argv[2])).convert('RGB')).astype(int)
b = np.asarray(Image.open(sys.argv[3]).convert('RGB')).astype(int)
print('sizes', a.shape, b.shape, 'max diff', int(np.abs(a - b).max()) if a.shape == b.shape else 'n/a',
      'texels differing', int((np.abs(a - b).max(-1) > 0).sum()) if a.shape == b.shape else 'n/a')
