"""matcol.py <Head|Body>: material of every texel from the id bake (laces, studs, buckles; linings and eyes from the mesh) -> work/<set>_mat.npz (mat index into MATS, 2048) and work/<set>_flat.png, the plain sRGB colours of the paint views."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; N = 2048; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N)
COL = dict(belt=(.040, .034, .032), blue=(.02, .035, .22), bone=(.52, .34, .10), boot=(.032, .033, .040), breeches=(.19, .100, .045), cord=(.085, .048, .028), eye=(.62, .60, .56), gold=(.52, .33, .09), green=(.045, .20, .035), grip=(.09, .05, .03), hair=(.030, .021, .015), iris=(.10, .13, .15), leather=(.075, .042, .024), skin=(.52, .29, .20), sole=(.018, .016, .016), steel=(.38, .39, .42), sword=(.42, .43, .46))
M = json.loads((P / f'work/{which}_id.json').read_text()); names = sorted(set(M) | set(COL)); own = R['face'] >= 0; fm = np.array([names.index(str(x)) for x in g['mats']])[q['mat']]; mat = np.where(own, fm[R['face']], -1)
im = np.asarray(Image.open(P / f'work/{which}_id.png').convert('L'), int); k = im.shape[0] // N; im = im[k // 2::k, k // 2::k]; b = np.round(im / 8).astype(int) - 1; ok = own & (np.abs(im - 8 * (b + 1)) <= 1) & (b >= 0) & (b < len(M)) & ~q['lin'][R['face']]; pn = np.array([str(x) for x in g['parts']])[np.maximum(R['part'], 0)]; bn = np.array(M + ['?'])[np.clip(b, 0, len(M))]; ok &= which == 'Body'; look = np.array([names.index(m) for m in M] + [0]); mat = np.where(ok, look[np.clip(b, 0, len(M))], mat)
for i, n in enumerate(names): print(n, int((mat == i).sum()), end='; ')
np.savez(P / f'work/{which}_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL.get(n, (.3, .3, .3)) for n in names])[mat[tuple(near)]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
