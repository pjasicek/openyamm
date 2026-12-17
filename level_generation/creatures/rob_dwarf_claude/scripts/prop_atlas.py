"""A prop's two profile masters (01_profile, 02_front: 1024x2048 RGBA) side by side in one 1024x1024 RGB texture
(each 512x1024), transparent pixels filled from the nearest opaque one (no background bleeds into the edges).
Usage: prop_atlas.py <prop dir> <atlas png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

D = Path(sys.argv[1])
halves = []
for name in ('01_profile', '02_front'):
    im = np.asarray(Image.open(D / f'{name}.png').convert('RGBA'))
    opaque = im[..., 3] > 128
    _, (iy, ix) = ndimage.distance_transform_edt(~opaque, return_indices=True)
    rgb = im[iy, ix, :3]
    halves.append(np.asarray(Image.fromarray(rgb).resize((512, 1024), Image.LANCZOS)))
Image.fromarray(np.concatenate(halves, 1)).save(sys.argv[2])
print('ATLAS', sys.argv[2])
