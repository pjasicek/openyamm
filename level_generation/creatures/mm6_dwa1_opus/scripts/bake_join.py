"""bake_join.py <set> <shards>: the shards of bake.py -> work/uv/<set>_{normal,id,cav,ao}.png at twice the final size. Normals that are empty or point into the surface (the ray met the back of a lock or lining) take the nearest good ones, softened."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; U = P / 'work/uv'; w, n = sys.argv[1], int(sys.argv[2]); Image.MAX_IMAGE_PIXELS = None; rd = lambda k, i, m: np.asarray(Image.open(U / f'bake/{w}_{k}_{i}.png').convert(m)).copy()
for k, m, e in (('normal', 'RGB', (128, 128, 255)), ('id', 'L', 0), ('cav', 'L', 255)):
    a = rd(k, 0, m)
    for i in range(1, n): b = rd(k, i, m); d = np.abs(b.astype(int) - e); s = d.max(-1) > 1 if m == 'RGB' else d > 1; a[s] = b[s]
    if k == 'normal':
        v = a.astype('f4') / 127.5 - 1; bad = ndimage.binary_dilation((np.linalg.norm(v, axis=2) < .6) | (v[..., 2] < .15), iterations=2); i = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); q = v[tuple(i)]; s = np.stack([ndimage.gaussian_filter(q[..., c], 6) for c in range(3)], -1); v[bad] = s[bad]; v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6); a = ((v * .5 + .5) * 255 + .5).clip(0, 255).astype('u1'); print(w, 'normals repaired, share', round(float(bad.mean()), 4))
    Image.fromarray(a).save(U / f'{w}_{k}.png')
Image.fromarray(rd('ao', 0, 'L')).save(U / f'{w}_ao.png'); i = np.asarray(Image.open(U / f'{w}_id.png')); print('JOINED', w, 'texels with detail', round(float((i > 0).mean()), 3))
