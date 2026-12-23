"""clean_normal.py <Head|Body>: baked normals that point into the surface or steeper than 70 degrees (rays that caught a neighbour's inside) are filled from sound texels round them."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]
for w in sys.argv[1:]:
    f = P / f'work/{w}_normal.png'; a = np.asarray(Image.open(f).convert('RGB'), 'f4') / 127.5 - 1; l = np.linalg.norm(a, axis=2); bad = (l < .6) | (a[..., 2] / np.maximum(l, 1e-6) < .34); bad = ndimage.binary_dilation(bad, iterations=2); i = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); n = a[tuple(i)]; s = np.stack([ndimage.gaussian_filter(n[..., c], 4) for c in range(3)], -1); n[bad] = s[bad] * [.6, .6, 1]; n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * .5 + .5) * 255 + .5).astype('u1')).save(f); print('CLEAN', w, 'share', round(float(bad.mean()), 4))
