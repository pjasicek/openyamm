"""Paint, step 4: flat.py: joins the normal shards of Body, repairs empty or inverted normals, writes work/<set>_flat.png, the plain colours of the views that are painted over."""
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, sets
Image.MAX_IMAGE_PIXELS = None; WD = sets.WD; COL = dict(plate=(.34, .34, .335), limb=(.36, .09, .03), wrap=(.035, .033, .035), brass=(.40, .24, .075), redwood=(.20, .04, .02), steel=(.26, .26, .28), steeldark=(.12, .12, .125), string=(.25, .16, .09), shaft=(.42, .31, .19), feather=(.58, .53, .43), point=(.22, .22, .24), belt=(.045, .045, .055), bone=(.50, .47, .35), boot=(.042, .042, .052), cloth=(.09, .19, .10), coat=(.13, .075, .045), dark=(.012, .010, .010), glove=(.042, .042, .052), lining=(.012, .010, .010), mail=(.17, .145, .125), sinew=(.18, .06, .04), teeth=(.55, .48, .33))
for w in __import__("sys").argv[1:] or sets.SIZE:
    fs = sorted(WD.glob(f'{w}_normal_[0-9].png')); assert fs or w == 'Bow', 'no baked normals for ' + w; N = np.full((sets.SIZE[w] * 2,) * 2 + (3,), (128, 128, 255), 'u1') if not fs else None
    for f in fs:
        a = np.array(Image.open(f).convert('RGB')); N = a if N is None else N; k = np.abs(a.astype(int) - [128, 128, 255]).max(2) > 1; N[k] = a[k]
    Image.fromarray(N).save(WD / f'{w}_normal_raw.png'); a = N.astype('f4') / 127.5 - 1; n = np.linalg.norm(a, axis=2); bad = ndimage.binary_dilation((n < .6) | (a[..., 2] < .15), iterations=2); i = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); b = a[tuple(i)]; s = np.stack([ndimage.gaussian_filter(b[..., c], 4) for c in range(3)], -1); a[bad] = s[bad]; a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6); Image.fromarray(((a * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(WD / f'{w}_normal.png')
    R = raster.load(w, 2048); m = np.load(WD / f'frozen/geo_{w}.npz')['mat']; own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); c = np.array([COL[k] for k in sets.MATS])[m[R['face'][near]]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(WD / f'{w}_flat.png'); print(w, 'fill', round(float(own.mean()), 3), 'normals repaired', round(float(bad.mean()), 4))
