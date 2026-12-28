"""join.py <set> [n]: shards of the normal bake put together; normals that are empty or point into the surface (the ray met the back of a lock of fur) take the nearest good ones, softened -> work/<set>_normal.png"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[2]; WD = P / 'work'; w = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 0; A = None
for f in ([WD / f'{w}_normal_{i}.png' for i in range(n)] if n else [WD / f'{w}_normal_0.png']):
    a = np.array(Image.open(f).convert('RGB'))
    if A is None: A = a; continue
    k = np.abs(a.astype(int) - [128, 128, 255]).max(2) > 1; A[k] = a[k]
a = A.astype('f4') / 127.5 - 1; l = np.linalg.norm(a, axis=2); bad = ndimage.binary_dilation((l < .6) | (a[..., 2] < .12), iterations=2); md = np.stack([ndimage.median_filter(a[::2, ::2, c], 9) for c in range(3)], -1).repeat(2, 0).repeat(2, 1); q = np.load(WD / f'frozen/geo_{w}.npz')
if w == 'Body':                                             # single specks on the cloth: far off the middle value round them
    import raster; R = raster.load(w, a.shape[0] // 2); c_ = (np.isin(q['part'].astype(str), ('Vest', 'Trousers'))[R['face']] & (R['face'] >= 0)); c_ = ndimage.binary_erosion(c_, iterations=5).repeat(2, 0).repeat(2, 1); sp = c_ & (np.linalg.norm(a - md, axis=2) > .38); print('specks', round(float(sp.mean()), 5)); bad |= ndimage.binary_dilation(sp, iterations=4)
i = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); b = a[tuple(i)]; s = np.stack([ndimage.gaussian_filter(b[..., c], 4) for c in range(3)], -1); a[bad] = s[bad];
if w == 'Body': z_ = R['pos'][..., 2]; b_ = (q['part'].astype(str)[R['face']] == 'Boots') & (R['face'] >= 0); t_ = z_[b_].max(); f_ = np.where(b_, np.clip((z_ - t_ + .085) / .02, 0, 1), 0).repeat(2, 0).repeat(2, 1)[..., None]; a = a * (1 - f_) + np.array([0, 0, 1.]) * f_      # top of the boots, inside the trouser legs: the detailed shaft is drawn in there, the rays missed it
a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6); Image.fromarray(((a * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(WD / f'{w}_normal.png'); print(w, 'normals repaired, share', round(float(bad.mean()), 4))
