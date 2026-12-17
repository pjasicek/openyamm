"""Paint views for the Meshy retexture (reviewer notes, 2026-12-11):
1. alpha < 16 -> 0, and the faint haze islands not connected to the figure (alpha >= 128 core) cleared;
2. edge fill by nearest-texel extension: pixels inside the base master's outline (the mesh's own silhouette: bracers,
   sandals, the far leg) but outside this master's, below the shoulders, get the nearest opaque master pixel's colour
   (full alpha); the head and hair outline stay as drawn (the hair is new geometry);
3. RGB zeroed under alpha 0.
Usage: prep_views.py <masters dir> <base masters dir> <out dir> [names...]"""
import sys
import os
import numpy as np
from PIL import Image
from scipy import ndimage

src, base_dir, out = sys.argv[1:4]
names = sys.argv[4:] or ['01_front.png', '02_back.png', '03_left.png', '04_right.png']
os.makedirs(out, exist_ok=True)
HEAD_FRAC = 0.20
for name in names:
    im = np.asarray(Image.open(f'{src}/{name}').convert('RGBA')).copy()
    a = im[..., 3].astype(np.int32)
    a[a < 16] = 0
    core = a >= 128
    lab, n = ndimage.label(core)
    big = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
    lab2, _ = ndimage.label(a > 0, structure=np.ones((3, 3)))
    keep_ids = np.unique(lab2[big])
    keep = np.isin(lab2, keep_ids[keep_ids > 0])
    a[~keep] = 0
    base = np.asarray(Image.open(f'{base_dir}/{name}').convert('RGBA'))[..., 3] >= 128
    rows = np.where(big.any(1))[0]
    top, bot = rows.min(), rows.max()
    fill = base & (a < 128)
    fill[:int(top + HEAD_FRAC * (bot - top))] = False
    src_px = a >= 200
    _, (iy, ix) = ndimage.distance_transform_edt(~src_px, return_indices=True)
    rgb = im[..., :3].copy()
    rgb[fill] = im[iy[fill], ix[fill], :3]
    a[fill] = 255
    rgb[a == 0] = 0
    outim = np.dstack([rgb, a]).astype(np.uint8)
    Image.fromarray(outim).save(f'{out}/{name}')
    print(name, 'filled px', int(fill.sum()), 'cleared haze px', int(((im[..., 3] > 0) & (a == 0)).sum()),
          'opaque', int((a > 0).sum()))
