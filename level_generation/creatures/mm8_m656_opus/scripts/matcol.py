"""matcol.py <set>: material of every texel from the id bake (linings and eyes from the mesh) -> work/<set>_mat.npz (mat index into names, 2048) and work/<set>_flat.png, the plain sRGB colours of the paint views."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; N = 2048; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N)
COL = {'tunic': (.13, .115, .055), 'rim': (.16, .075, .035), 'stud': (.60, .40, .10), 'plate': (.075, .070, .045), 'steel': (.20, .21, .23), 'dark': (.03, .03, .032), 'horn': (.42, .37, .27), 'copper': (.42, .17, .08), 'belt': (.045, .036, .030), 'bplate': (.62, .45, .26), 'strap': (.045, .040, .040), 'pants': (.045, .15, .055), 'boot': (.070, .066, .068), 'fur': (.33, .18, .075), 'sole': (.03, .022, .018),
       'glove': (.13, .115, .055), 'gstud': (.60, .40, .10), 'skin': (.46, .23, .14), 'lip': (.40, .18, .125), 'brow': (.12, .055, .025), 'hair': (.16, .070, .028), 'eye': (.55, .53, .50), 'iris': (.16, .24, .30), 'pupil': (.02, .012, .01), 'shirt': (.05, .048, .042), 'blade': (.42, .44, .47), 'grip': (.10, .045, .025), 'guard': (.38, .17, .085), 'scab': (.035, .032, .032)}
M = json.loads((P / f'work/{which}_id.json').read_text()); names = sorted(set(M) | set(COL)); own = R['face'] >= 0; fm = np.array([names.index(str(x)) for x in q['mat']]); mat = np.where(own, fm[R['face']], -1)
im = np.asarray(Image.open(P / f'work/{which}_id.png').convert('L').resize((2 * N, 2 * N), Image.NEAREST), int)[1::2, 1::2]; b = np.round(im / 6).astype(int) - 1; ok = own & (np.abs(im - 6 * (b + 1)) <= 1) & (b >= 0) & (b < len(M)) & ~q['lin'][R['face']]; look = np.array([names.index(m) for m in M] + [0]); new = look[np.clip(b, 0, len(M))]; has = np.zeros((len(g['parts']), len(names)), bool)
for i, n in enumerate(g['parts'] if which in ('Body', 'Head') else [which]): F = P / 'work/frozen' / ('parts' if which in ('Body', 'Head') else 'props') / f'{n}.npz'; has[i, [names.index(str(x)) for x in np.unique(np.load(F)['m'])]] = True
if which == 'Body': has[[k for k, n in enumerate(g['parts']) if n.split('.')[0] in ('Helmet', 'Nasal', 'Collar', 'Pauldron')], names.index('stud')] = True      # rivets
ok &= has[np.maximum(R['part'], 0), new]      # half tones between two numbers are no third material
if which == 'Body': has[:, names.index('dark')] = False; has[[k for k, n in enumerate(g['parts']) if n in ('Tunic', 'Tabs')]] = False; ok &= has[np.maximum(R['part'], 0), new]      # layers close together: here the game mesh knows better
mat = np.where(ok, new, mat)
for i, n in enumerate(names):
    if (mat == i).any(): print(n, int((mat == i).sum()), end='; ')
np.savez(P / f'work/{which}_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL.get(n, (.3, .3, .3)) for n in names])[mat[tuple(near)]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
