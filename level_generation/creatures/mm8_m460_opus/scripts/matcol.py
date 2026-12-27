"""matcol.py <Head|Body>: material of every texel from the id bake (laces, buttons; linings and eyes from the mesh) -> work/<set>_mat.npz (mat index into MATS, 2048) and work/<set>_flat.png, the plain sRGB colours of the paint views."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; W_ = P / ('work/tmp/trial' if (P / 'work/tmp/TRIAL').exists() else 'work'); FZ = W_ / 'frozen'; which = sys.argv[1]; N = 2048; g = np.load(FZ / 'rig.npz'); q = np.load(W_ / f'geo_{which}.npz'); R = raster.load(which, N)
COL = dict(robe=(.26, .10, .045), lining=(.05, .02, .015), gold=(.60, .42, .14), pale=(.70, .58, .34), cream=(.68, .60, .46), red=(.42, .025, .035), stone=(.72, .64, .44), skin=(.50, .27, .18), face=(.50, .27, .18), sole=(.08, .03, .025), hair=(.215, .107, .055), eye=(.85, .72, .10), iris=(.95, .85, .20))
M = json.loads((W_ / f'{which}_id.json').read_text()); names = sorted(set(M) | set(COL)); own = R['face'] >= 0; fm = np.array([names.index(str(x)) for x in g['mats']])[q['mat']]; mat = np.where(own, fm[R['face']], -1)
im = np.asarray(Image.open(W_ / f'{which}_id.png').convert('L'), int); k = im.shape[0] // N; im = im[k // 2::k, k // 2::k]; b = np.round(im / 8).astype(int) - 1; ok = own & (np.abs(im - 8 * (b + 1)) <= 1) & (b >= 0) & (b < len(M)) & ~q['lin'][R['face']]; pn = np.array([str(x) for x in g['parts']])[np.maximum(R['part'], 0)]; bn = np.array(M + ['?'])[np.clip(b, 0, len(M))]; ok &= np.isin(pn, ('Band', 'Belt')) & np.isin(bn, ('red', 'cream', 'stone', 'gold')); look = np.array([names.index(m) for m in M] + [0]); mat = np.where(ok, look[np.clip(b, 0, len(M))], mat)
for i, n in enumerate(names): print(n, int((mat == i).sum()), end='; ')
np.savez(W_ / f'{which}_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL.get(n, (.3, .3, .3)) for n in names])[mat[tuple(near)]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(W_ / f'{which}_flat.png'); print('FLAT', which)
