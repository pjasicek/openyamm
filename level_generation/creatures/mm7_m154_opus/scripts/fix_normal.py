"""Step 3b2: fix_normal.py <Head|Body>: texels of the raw bake whose ray hit nothing or a wrong surface (black, or leaning over 75 degrees) take the nearest good normal; eyes are plain. Keeps <set>_normal_raw.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; w = sys.argv[1]; f, raw = P / f'work/{w}_normal.png', P / f'work/{w}_normal_raw.png'; raw.write_bytes(f.read_bytes()); a = np.asarray(Image.open(raw).convert('RGB'), 'f4') / 127.5 - 1; N = len(a); R = raster.load(w, N); part = R['part']; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; own = part >= 0
l = np.linalg.norm(a, axis=2); bad = own & ((a[..., 2] < .26) | (l < .6)); bad = ndimage.binary_dilation(bad, iterations=1) & own; good = own & ~bad
for p in np.unique(part[own]):
    m = part == p
    if names[p].startswith(('Eye', 'Fletching', 'String')): a[m] = [0, 0, 1]; continue
    b = m & bad
    if b.sum(): print(f'{names[p]:12s} replaced {b.sum() / m.sum():.3f}')
    if b.any() and (m & good).any(): i = ndimage.distance_transform_edt(~(m & good), return_distances=False, return_indices=True); a[b] = a[i[0][b], i[1][b]]
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); a = a[tuple(i)]; a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6); Image.fromarray(((a * .5 + .5) * 255 + .5).astype('u1')).save(f)
