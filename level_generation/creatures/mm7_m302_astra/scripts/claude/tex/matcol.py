"""matcol.py <set>: material of every texel (from the mesh: every part has one) -> work/tex/<set>_mat.npz (mat index into names, 2048) and <set>_flat.png, the plain sRGB colours of the renders that are painted over."""
import sys, os
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[3]; WD = P / os.environ.get('WORKDIR', 'work/tex'); which = sys.argv[1]; N = 2048; q = np.load(WD / f'frozen/geo_{which}.npz'); R = raster.load(which, N)
COL = dict(skin='c99a78', lip='b07a68', hair='6e4422', felt='3e7a3a', knit='3f7f3c', hide='6b4028', fleece='d9d2be', suede='a89370', lace='4a3020', bracer='5a3424', belt='4e2f20', boot='6a4128', sole='2c2019', stud='a8a49a', buckle='a09c92', wood='7a5840', eye='ddd4c6', iris='4a6a78', pupil='100c0a', dark='1c1210')
names = sorted(COL); own = R['face'] >= 0; fm = np.array([names.index(str(x)) for x in q['mat']]); mat = np.where(own, fm[R['face']], -1); np.savez(WD / f'{which}_mat.npz', mat=mat.astype('i2'), names=names)
tint = np.zeros((N, N), 'f4')
if which == 'Head':                                        # where the beard leaves the cheek and round the brows the render already shows thinning hair on the skin: the painter turns it into single short hairs, no hard edge is left
    from scipy.spatial import cKDTree
    pn = np.array([str(x) for x in np.load(WD / 'frozen/rig.npz')['parts']])[R['part']]; sk = own & (mat == names.index('skin')) & (pn == 'Skin'); X = R['pos'][sk]; ears = np.abs(X[:, 0]) > .112
    ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); rn = np.random.default_rng(5).normal(size=(48, 48, 48)); rn = ndimage.gaussian_filter(rn, .7, mode='wrap'); rn /= rn.std(); no = ndimage.map_coordinates(rn, (X / [.0022, .0022, .006]).T % 48, order=1, mode='grid-wrap')
    b = own & (pn == 'Beard') & ~q['lin'][R['face']] & (R['pos'][..., 2] > 1.05); d = cKDTree(R['pos'][b][::3]).query(X, workers=6)[0]; t1 = (1 - ss(.0035, .014, d + .0016 * no)) * (X[:, 2] > 1.070) * (X[:, 1] < -.01) * ~ears
    b = own & (pn == 'Brow'); d = cKDTree(R['pos'][b][::3]).query(X, workers=6)[0]; t2 = .8 * (1 - ss(.0005, .0055, d + .0012 * no)); tint[sk] = np.maximum(t1, t2); print('tinted skin texels', int((tint > .3).sum()))
np.savez_compressed(WD / f'{which}_tint.npz', tint=tint)
near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([list(bytes.fromhex(COL[n])) for n in names], 'u1')[mat[tuple(near)]]; k_ = tint[tuple(near)][..., None]; c = (c * (1 - k_) + k_ * np.array(list(bytes.fromhex(COL['hair'])))).astype('u1'); Image.fromarray(c).save(WD / f'{which}_flat.png'); print('FLAT', which, {n: int((mat == i).sum()) for i, n in enumerate(names) if (mat == i).any()})
