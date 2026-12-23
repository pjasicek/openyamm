"""fix_normal.py [Head|Body ...]: linings and lid edges were baked from the back of the outer cloth, so their tangent normals point INTO the surface (blue below 128). Seen from inside, the same
cloth has the opposite normal: those texels are negated (the folds stay), the few near-tangential ones and stray hits between the turns of a curl take their neighbours' direction. Keeps the raw bake as work/<set>_normal_raw.png."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None; P = Path(__file__).resolve().parents[1]
for w in sys.argv[1:] or ('Head', 'Body'):
    f, raw = P / f'work/{w}_normal.png', P / f'work/{w}_normal_raw.png'
    if not raw.exists(): shutil.copyfile(f, raw)
    n = np.asarray(Image.open(raw).convert('RGB'), 'f4') / 127.5 - 1; z = n[..., 2].copy(); back = ndimage.binary_opening(z < -.15, iterations=1); back = ndimage.binary_dilation(back, iterations=2) & (z < 0) | back
    n[back] *= -1; low = n[..., 2] < .35; good = ndimage.gaussian_filter((~low).astype('f4'), 5); near = ndimage.gaussian_filter(n * ~low[..., None], (5, 5, 0)) / np.maximum(good, .02)[..., None]; near[good < .02] = [0, 0, 1]; near /= np.maximum(np.linalg.norm(near, axis=2, keepdims=True), 1e-6); soft = ndimage.gaussian_filter(ndimage.binary_dilation(low, iterations=2).astype('f4'), 1.2)[..., None]; soft[low] = 1; n = n * (1 - soft) + near * soft; n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
    Image.fromarray(((n * .5 + .5) * 255 + .5).astype('u1')).save(f); print(w, 'turned', round(float(back.mean()), 4), 'taken from neighbours', round(float(low.mean()), 4), 'blue below 128 before', round(float((z < 0).mean()), 4), 'after', round(float((n[..., 2] < 0).mean()), 5), 'min z', round(float(n[..., 2].min()), 3))
