"""clean_normal.py <Head|Body>: baked normals that are empty or point into the surface (the ray met the back of a lock) take the nearest good ones, softened. Rewrites work/<set>_normal.png once (keeps _normal_raw.png)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[3]; import os; WD = P / os.environ.get('WORKDIR', 'work/tex'); w = sys.argv[1]; Image.MAX_IMAGE_PIXELS = None; f = WD / f'{w}_normal.png'; raw = WD / f'{w}_normal_raw.png'
if not raw.exists(): f.rename(raw)
a = np.asarray(Image.open(raw).convert('RGB'), 'f4') / 127.5 - 1; n = np.linalg.norm(a, axis=2); bad = ndimage.binary_dilation((n < .6) | (a[..., 2] < .15), iterations=2); i = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); b = a[tuple(i)]; s = np.stack([ndimage.gaussian_filter(b[..., c], 4) for c in range(3)], -1); a[bad] = s[bad]; a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6)
Image.fromarray(((a * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(f); print(w, 'normals repaired, share', round(float(bad.mean()), 4))
