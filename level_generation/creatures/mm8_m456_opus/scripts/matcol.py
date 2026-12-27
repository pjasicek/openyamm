"""matcol.py <set>: material of every texel from the id bake (linings and eyes from the mesh) -> work/<set>_mat.npz (mat index into names, 2048) and work/<set>_flat.png, the plain sRGB colours of the paint views."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; import os; WD = P / os.environ.get('WORKDIR', 'work'); which = sys.argv[1]; N = 2048; g = np.load(WD / 'frozen/rig.npz'); q = np.load(WD / f'frozen/geo_{which}.npz'); R = raster.load(which, N)
COL = {'plate1': (.30, .32, .34), 'legsteel': (.27, .29, .31), 'gold': (.46, .29, .09), 'bronze': (.17, .105, .05), 'mail': (.10, .105, .11), 'web': (.05, .052, .055), 'scale': (.012, .16, .045), 'crest': (.03, .20, .075), 'cord': (.016, .014, .014), 'dark': (.02, .02, .022), 'sole': (.03, .022, .018),
       'skin': (.46, .23, .14), 'lip': (.40, .18, .125), 'brow': (.16, .07, .03), 'beard': (.30, .13, .045), 'eye': (.55, .53, .50), 'iris': (.16, .24, .30), 'pupil': (.02, .012, .01), 'sblade': (.075, .062, .052), 'grip': (.10, .035, .02), 'guard': (.05, .048, .05)}
M = json.loads((WD / f'{which}_id.json').read_text()); names = sorted(set(M) | set(COL)); own = R['face'] >= 0; fm = np.array([names.index(str(x)) for x in q['mat']]); mat = np.where(own, fm[R['face']], -1)
im = np.asarray(Image.open(WD / f'{which}_id.png').convert('L').resize((2 * N, 2 * N), Image.NEAREST), int)[1::2, 1::2]; b = np.round(im / 6).astype(int) - 1; ok = own & (np.abs(im - 6 * (b + 1)) <= 1) & (b >= 0) & (b < len(M)) & ~q['lin'][R['face']]; look = np.array([names.index(m) for m in M] + [0]); new = look[np.clip(b, 0, len(M))]; has = np.zeros((len(g['parts']), len(names)), bool)
for i, n in enumerate(g['parts'] if which in ('Body', 'Head') else [which]): F = WD / 'frozen' / ('parts' if which in ('Body', 'Head') else 'props') / f'{n}.npz'; has[i, [names.index(str(x)) for x in np.unique(np.load(F)['m'])]] = True
if which == 'Body': has[[k for k, n in enumerate(g['parts']) if n == 'Cuirass'], names.index('cord')] = True      # the lacing
ok &= has[np.maximum(R['part'], 0), new]      # half tones between two numbers are no third material
if which == 'Body': has[:, names.index('dark')] = False; ok &= has[np.maximum(R['part'], 0), new]      # layers close together: here the game mesh knows better
mat = np.where(ok, new, mat)
for i, n in enumerate(names):
    if (mat == i).any(): print(n, int((mat == i).sum()), end='; ')
np.savez(WD / f'{which}_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL.get(n, (.3, .3, .3)) for n in names])[mat[tuple(near)]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(WD / f'{which}_flat.png'); print('FLAT', which)
