"""matcol.py <Head|Body>: material of every texel from the id bake (laces, buttons; linings and eyes from the mesh) -> work/<set>_mat.npz (mat index into MATS, 2048) and work/<set>_flat.png, the plain sRGB colours of the paint views."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; N = 2048; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N)
COL = dict(leather=(.16, .075, .032), beard=(.13, .055, .022), boot=(.14, .065, .028), sole=(.05, .03, .018), pouch=(.22, .10, .04), steel=(.45, .45, .47), dark=(.03, .028, .028), dye=(.02, .21, .06), cord=(.40, .37, .32), eye=(.55, .53, .50), iris=(.10, .17, .28), skin=(.50, .24, .15), wool=(.42, .40, .36), band=(.012, .012, .014), sword=(.3, .3, .3))
M = json.loads((P / f'work/{which}_id.json').read_text()); names = sorted(set(M) | set(COL)); own = R['face'] >= 0; fm = np.array([names.index(str(x)) for x in g['mats']])[q['mat']]; mat = np.where(own, fm[R['face']], -1)
im = np.asarray(Image.open(P / f'work/{which}_id.png').convert('L'), int); k = im.shape[0] // N; im = im[k // 2::k, k // 2::k]; b = np.round(im / 8).astype(int) - 1; ok = own & (np.abs(im - 8 * (b + 1)) <= 1) & (b >= 0) & (b < len(M)) & ~q['lin'][R['face']]; pn = np.array([str(x) for x in g['parts']])[np.maximum(R['part'], 0)]; bn = np.array(M + ['?'])[np.clip(b, 0, len(M))]; ok &= (np.char.startswith(pn, 'Boot') & np.isin(bn, ('boot', 'cord'))) | (np.char.startswith(pn, 'Sheath') & np.isin(bn, ('dark', 'leather', 'steel'))); look = np.array([names.index(m) for m in M] + [0]); mat = np.where(ok, look[np.clip(b, 0, len(M))], mat)
for i, n in enumerate(names): print(n, int((mat == i).sum()), end='; ')
np.savez(P / f'work/{which}_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL.get(n, (.3, .3, .3)) for n in names])[mat[tuple(near)]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
