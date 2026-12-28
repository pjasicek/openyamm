"""Paint, step 4: flat.py: joins the normal shards of Body, repairs empty or inverted normals, writes work/<set>_flat.png, the plain colours of the views that are painted over."""
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, sets
Image.MAX_IMAGE_PIXELS = None; WD = sets.WD; COL = dict(bone=(.50, .43, .31), teeth=(.52, .44, .30), dark=(.012, .010, .010), eye=(.45, .012, .008), blade=(.36, .16, .075), fitting=(.30, .13, .06), grip=(.16, .075, .04))
for w in __import__("sys").argv[1:] or sets.SIZE:
    fs = sorted(WD.glob(f'{w}_normal_[0-9].png')) or [WD / f'{w}_normal_raw.png' if (WD / f'{w}_normal_raw.png').exists() else WD / f'{w}_normal.png']; N = None
    for f in fs:
        a = np.array(Image.open(f).convert('RGB')); N = a if N is None else N; k = np.abs(a.astype(int) - [128, 128, 255]).max(2) > 1; N[k] = a[k]
    Image.fromarray(N).save(WD / f'{w}_normal_raw.png'); a = N.astype('f4') / 127.5 - 1; n = np.linalg.norm(a, axis=2); bad = ndimage.binary_dilation((n < .6) | (a[..., 2] < .15), iterations=2); i = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); b = a[tuple(i)]; s = np.stack([ndimage.gaussian_filter(b[..., c], 4) for c in range(3)], -1); a[bad] = s[bad]; a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6); Image.fromarray(((a * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(WD / f'{w}_normal.png')
    R = raster.load(w, 2048); m = np.array([sets.MATS.index(sets.material(str(x))) for x in sets.source(w)['parts']]); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); c = np.array([COL[k] for k in sets.MATS])[m[R['part'][near]]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(WD / f'{w}_flat.png'); print(w, 'fill', round(float(own.mean()), 3), 'normals repaired', round(float(bad.mean()), 4))
