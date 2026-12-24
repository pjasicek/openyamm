"""matcol.py <Head|Body>: material of every texel (from the mesh) -> work/<set>_mat.npz (mat index, names, 2048) and work/<set>_flat.png, the plain sRGB colours of the paint views."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; N = 2048; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); names = [str(x) for x in g['mats']]; own = R['face'] >= 0
COL = dict(metal=(.30, .30, .32), rim=(.40, .40, .43), robe=(.02, .02, .024), lining=(.008, .008, .01), border=(.55, .54, .56), cord=(.62, .60, .56), bone=(.55, .52, .46), shoe=(.03, .026, .026), sole=(.02, .018, .018), skin=(.17, .17, .25), hair=(.66, .66, .74), eye=(.9, .9, .9), iris=(.9, .9, .9))
mat = np.where(own, q['mat'][R['face']], -1); np.savez(P / f'work/{which}_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL.get(n, (.3, .3, .3)) for n in names])[mat[tuple(near)]]
Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which, {n: int((mat == i).sum()) for i, n in enumerate(names)}, 'atlas', round(float(own.mean()), 3))
