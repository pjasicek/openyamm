"""Reviewer 3: master-transparent pixels deep inside the base figure (>= 6 px from the base edge)."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

for master_path, base_path in zip(sys.argv[1::2], sys.argv[2::2]):
    m = np.array(Image.open(master_path).convert('RGBA'))[..., 3] > 127
    b = np.array(Image.open(base_path).convert('RGBA'))[..., 3] > 127
    deep = ndimage.distance_transform_edt(b) >= 6
    holes = deep & ~m
    lab, n = ndimage.label(holes)
    print(f"{master_path.split('creatures/')[-1]}: {int(holes.sum())} px ({100.0 * holes.sum() / b.sum():.2f} %), "
          f"{n} pieces")
