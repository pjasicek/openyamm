"""work/Sword_mat.npz, Sword_flat.png and a flat Sword_normal.png from geo_Sword.npz (matcol.py for the falchion, which has no detailed mesh)."""
from pathlib import Path
import re, numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; N = 2048; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / 'work/geo_Sword.npz'); R = raster.load('Sword', N); COL = eval(re.search(r'COL = (dict\(.*?\))\n', (P / 'scripts/matcol.py').read_text(), re.S).group(1)); names = sorted(COL); own = R['face'] >= 0
fm = np.array([names.index(str(x)) for x in g['mats']])[q['mat']]; mat = np.where(own, fm[R['face']], -1); np.savez(P / 'work/Sword_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL[n] for n in names])[mat[tuple(near)]]
Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(P / 'work/Sword_flat.png'); Image.fromarray(np.full((N, N, 3), (128, 128, 255), 'u1')).save(P / 'work/Sword_normal.png'); print('SWORD maps', {n: int((mat == i).sum()) for i, n in enumerate(names) if (mat == i).any()})
