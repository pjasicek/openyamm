"""Coverage and part masks of the forearm tubes from tube_texmap.py's npz, for detail_ratio.py.
Usage: texmap_masks.py <texmap.npz> <coverage png> <part png>"""
import sys

import numpy as np
from PIL import Image

z = np.load(sys.argv[1])
part = z['part']
Image.fromarray(((part > 0) * 255).astype(np.uint8)).save(sys.argv[2])
Image.fromarray(part.astype(np.uint8)).save(sys.argv[3])
print('MASKS', {int(v): int((part == v).sum()) for v in np.unique(part)})
