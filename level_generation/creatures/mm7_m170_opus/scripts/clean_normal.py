"""Rays that hit a wrong surface: clean_normal.py <Head|Body>. work/<set>_normal_raw.png -> work/<set>_normal.png; also flattens the jagged relief of the baked borders (compose.py adds a straight one)."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; w = sys.argv[1]; raw = P / f'work/{w}_normal_raw.png'; out = P / f'work/{w}_normal.png'
if '--new' in sys.argv or not raw.exists(): shutil.copy(out, raw)
n = np.asarray(Image.open(raw).convert('RGB'), 'f4') / 127.5 - 1; N = len(n); part = raster.load(w, N)['part']; own = part >= 0; bad = own & ((n[..., 2] < .45) | (np.linalg.norm(n, axis=2) < .6)); bad = ndimage.binary_dilation(bad, iterations=5) & own; good = own & ~bad
b = ndimage.gaussian_filter(n * good[..., None], (14, 14, 0)); k = ndimage.gaussian_filter(good.astype('f4'), 14); f = np.where(k[..., None] > .02, b / np.maximum(k, .02)[..., None], [0, 0, 1]); n[bad] = f[bad]; print(w, 'stray normals', round(float(bad.sum() / own.sum()), 4))
if w == 'Body':
    z = np.load(P / 'work/Body_bd.npz'); near = own & (np.abs(z['sd']) < .009) & (z['w'] < .5); s = np.clip(1.6 - np.abs(z['sd']) / .0056, 0, 1)[..., None] * near[..., None]; k = ndimage.gaussian_filter(own.astype('f4'), 16); b = ndimage.gaussian_filter(n * own[..., None], (16, 16, 0)) / np.maximum(k, .05)[..., None]; n = n * (1 - s) + b * s
n[~own] = [0, 0, 1]; n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6); i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); n = n[tuple(i)]; Image.fromarray(((n + 1) * 127.5 + .5).clip(0, 255).astype('u1')).save(out)
