"""bake_join.py <set> <shares>: puts the shares of a normal bake together (each texel from the share that wrote it) and fills normals that point into the surface or stand steeper than 72 degrees from sound texels round them."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
W = Path(__file__).resolve().parents[1] / 'work'; s, n = sys.argv[1], int(sys.argv[2]); a = [np.asarray(Image.open(W / (f'{s}_normal_{i}.png' if n > 1 else f'{s}_normal.png')).convert('RGB')).astype(int) for i in range(n)]
flat = np.array([128, 128, 255]); d = np.stack([np.abs(x - flat).max(2) for x in a]); o = np.take_along_axis(np.stack(a), d.argmax(0)[None, ..., None], 0)[0]; v = o / 127.5 - 1; l = np.linalg.norm(v, axis=2); bad = (l < .6) | (v[..., 2] / np.maximum(l, 1e-6) < .31); bad = ndimage.binary_dilation(bad, iterations=2); i = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); m = v[tuple(i)]; k = np.stack([ndimage.gaussian_filter(m[..., c], 4) for c in range(3)], -1); m[bad] = k[bad] * [.6, .6, 1]; m /= np.maximum(np.linalg.norm(m, axis=2, keepdims=True), 1e-6)
Image.fromarray(((m * .5 + .5) * 255 + .5).astype('u1')).save(W / f'{s}_normal.png'); print('JOIN', s, 'filled', round(float(bad.mean()), 4)); [(W / f'{s}_normal_{i}.png').unlink() for i in range(n) if n > 1]
