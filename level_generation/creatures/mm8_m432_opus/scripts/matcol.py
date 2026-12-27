"""matcol.py <set>: material of every texel from the id bake (linings and eyes from the mesh) -> work/<set>_mat.npz (mat index into names, 2048) and work/<set>_flat.png, the plain sRGB colours of the paint views."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; N = 2048; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N)
COL = {'black': (.045, .047, .060), 'edge': (.16, .17, .20), 'gold': (.24, .175, .075), 'steel': (.36, .37, .40), 'stud': (.62, .42, .12), 'ring': (.42, .43, .46), 'dark': (.03, .03, .032), 'mail': (.05, .05, .055), 'lining': (.045, .038, .030), 'strap': (.17, .065, .035), 'pants': (.030, .030, .038), 'boot': (.075, .078, .090), 'cuff': (.12, .125, .14), 'glove': (.035, .035, .042), 'sole': (.02, .019, .018),
       'cloth': (.045, .29, .045), 'disca': (.09, .20, .12), 'discb': (.13, .42, .48), 'discr': (.12, .125, .14), 'skin': (.30, .105, .075), 'lip': (.24, .07, .055), 'brow': (.60, .60, .64), 'hair': (.55, .56, .62), 'eye': (.62, .64, .64), 'iris': (.40, .52, .55), 'pupil': (.02, .012, .012), 'blade': (.16, .17, .22), 'grip': (.03, .028, .028), 'guard': (.55, .37, .11)}
M = json.loads((P / f'work/{which}_id.json').read_text()); names = sorted(set(M) | set(COL)); own = R['face'] >= 0; fm = np.array([names.index(str(x)) for x in q['mat']]); mat = np.where(own, fm[R['face']], -1)
im = np.asarray(Image.open(P / f'work/{which}_id.png').convert('L').resize((2 * N, 2 * N), Image.NEAREST), int)[1::2, 1::2]; b = np.round(im / 6).astype(int) - 1; ok = own & (np.abs(im - 6 * (b + 1)) <= 1) & (b >= 0) & (b < len(M)) & ~q['lin'][R['face']]; look = np.array([names.index(m) for m in M] + [0]); new = look[np.clip(b, 0, len(M))]; has = np.zeros((len(g['parts']), len(names)), bool)
for i, n in enumerate(g['parts'] if which in ('Body', 'Head') else [which]): F = P / 'work/frozen' / ('parts' if which in ('Body', 'Head') else 'props') / f'{n}.npz'; has[i, [names.index(str(x)) for x in np.unique(np.load(F)['m'])]] = True
if which == 'Body': has[[k for k, n in enumerate(g['parts']) if n == 'Legs'], names.index('ring')] = True; has[[k for k, n in enumerate(g['parts']) if n.split('.')[0] in ('Girdle',)], names.index('stud')] = True      # rivets
ok &= has[np.maximum(R['part'], 0), new]      # half tones between two numbers are no third material
if which == 'Body': has[:, [names.index(x) for x in ('dark', 'mail', 'lining')]] = False; ok &= has[np.maximum(R['part'], 0), new]      # hidden stuff: here the game mesh knows better
mat = np.where(ok, new, mat)
for i, n in enumerate(names):
    if (mat == i).any(): print(n, int((mat == i).sum()), end='; ')
np.savez(P / f'work/{which}_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL.get(n, (.3, .3, .3)) for n in names])[mat[tuple(near)]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
