"""clean_normal.py <Head|Body>: where the bake looks away from the surface (rims of fins and feathers met their own back side) the normal eases to flat. Raw bake kept as *_normal_raw.png."""
import sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]
for w in sys.argv[1:]:
    f = P / f'work/{w}_normal.png'; r = P / f'work/{w}_normal_raw.png'
    if not r.exists() or r.stat().st_mtime < f.stat().st_mtime - 5: shutil.copy2(f, r)
    a = np.asarray(Image.open(r).convert('RGB'), 'f4') / 127.5 - 1; k = np.clip((a[..., 2] - .30) / .35, 0, 1); k = np.minimum(k, ndimage.gaussian_filter(k, 1.0))[..., None]; a = a * k + np.array([0, 0, 1]) * (1 - k); a /= np.maximum(np.linalg.norm(a, axis=2), 1e-6)[..., None]; Image.fromarray(((a * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(f); print('cleaned', w, 'share', round(float((k < .5).mean()), 4))
