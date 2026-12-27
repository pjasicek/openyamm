"""clean_normal.py <Head|Body>: baked normals that are empty or point into the surface (the ray met the back of a lock) take the nearest good ones, softened. Rewrites work/<set>_normal.png once (keeps _normal_raw.png)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; W_ = P / ('work/tmp/trial' if (P / 'work/tmp/TRIAL').exists() else 'work'); FZ = W_ / 'frozen'; w = sys.argv[1]; Image.MAX_IMAGE_PIXELS = None; f = W_ / f'{w}_normal.png'; raw = W_ / f'{w}_normal_raw.png'
if not raw.exists(): f.rename(raw)
a = np.asarray(Image.open(raw).convert('RGB'), 'f4') / 127.5 - 1; n = np.linalg.norm(a, axis=2); bad = ndimage.binary_dilation((n < .6) | (a[..., 2] < .15), iterations=2); i = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); b = a[tuple(i)]; s = np.stack([ndimage.gaussian_filter(b[..., c], 4) for c in range(3)], -1); a[bad] = s[bad]; a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6)
if w == 'Head':      # skin of the face: torn texels at the line of the lips and at the lids (the ray met the other lip) take the calm normal round them
    from PIL import ImageDraw
    g = np.load(W_ / 'geo_Head.npz'); z = np.load(FZ / 'rig.npz'); names = [str(x) for x in z['parts']]; m = Image.new('L', a.shape[1::-1]); d = ImageDraw.Draw(m); S = a.shape[0]
    for t_ in np.flatnonzero(np.isin(g['part'], [k for k, x in enumerate(names) if x == 'Skin'])): d.polygon([tuple(p) for p in (g['uv'][t_] * [1, -1] + [0, 1]) * S], fill=255)
    m = np.asarray(m) > 0; k_ = m.astype('f4'); blur = lambda x, s: ndimage.gaussian_filter(x * k_, s) / np.maximum(ndimage.gaussian_filter(k_, s), 1e-3); lo = np.stack([blur(a[..., c], 9) for c in range(3)], -1); torn = m & (np.linalg.norm(a - lo, axis=2) > .30); torn = ndimage.binary_dilation(torn, iterations=5) & m
    k_ = (m & ~torn).astype('f4'); lo = np.stack([blur(a[..., c], 7) for c in range(3)], -1); q = ndimage.gaussian_filter(torn.astype('f4'), 2)[..., None]; q = np.maximum(q, torn[..., None]) * m[..., None]; a = a * (1 - q) + lo * q; a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6); print('torn skin texels calmed', int(torn.sum()), 'of', int(m.sum()))
Image.fromarray(((a * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(f); print(w, 'normals repaired, share', round(float(bad.mean()), 4))
