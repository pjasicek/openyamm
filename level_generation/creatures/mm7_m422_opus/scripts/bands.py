"""Gold of the borders and of the front band, from the material bake: bands.py -> work/Body_band.png (4096: 255 = gold braid on the coat's front and the hems of coat and cape),
work/Body_bd.npz (sd = metres inside the border's edge, negative outside; hook = dark hooks of the front band)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; N = 4096; ids = np.asarray(Image.open(P / 'work/Body_id.png').convert('L')).astype(int); M = json.loads((P / 'work/Body_id.json').read_text()); R = raster.load('Body', N); part = R['part']; g = np.load(P / 'work/rig.npz'); names = [str(x) for x in g['parts']]; own = part >= 0
k = np.round(ids / 8).astype(int) - 1; mat = np.array(M + ['?'])[np.where((k < 0) | (k >= len(M)), len(M), k)]; gold = np.isin(mat, ('gold', 'golddark')); hook = (mat == 'golddark'); cloth = np.isin(part, [names.index('Skirt'), names.index('Cape')])
q = np.load(P / 'work/geo_Body.npz'); pos = R['pos']; from scipy.spatial import cKDTree; HEM = dict(Skirt=.0185, Cape=.0185); dist = np.full((N, N), 9., 'f4')
for n, w_ in HEM.items():                                   # the hem braid has one width, measured from the garment's own lower edge
    f = q['f'][q['part'] == names.index(n)]; u = np.unique(np.round(q['v'], 5), axis=0, return_inverse=True)[1].ravel()[f]; vv = np.zeros((u.max() + 1, 3)); vv[u.ravel()] = q['v'][f.ravel()]; e = np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]); e, c = np.unique(np.sort(e, 1), axis=0, return_counts=True); e = e[c == 1]; az = np.arctan2(vv[e].mean(1)[:, 0], -vv[e].mean(1)[:, 1]); low = np.array([m[2] < vv[:, 2].max() - .35 for m in vv[e].mean(1)]); d_ = np.linalg.norm(vv[e[:, 0]] - vv[e[:, 1]], axis=1); flat = np.abs(vv[e[:, 0], 2] - vv[e[:, 1], 2]) < .8 * d_; e = e[low & flat]; t = np.linspace(0, 1, 60)[None, :, None]; pt = (vv[e[:, 0]][:, None] * (1 - t) + vv[e[:, 1]][:, None] * t).reshape(-1, 3); m = part == names.index(n); dist[m] = cKDTree(pt).query(pos[m], workers=6)[0]; print(n, 'hem edges', len(e))
hem = np.where(part == names.index('Skirt'), HEM['Skirt'], HEM['Cape']); hd = hem - dist; front = ndimage.binary_opening(ndimage.binary_closing(gold & (part == names.index('Skirt')) & (np.abs(pos[..., 0]) < .06) & (pos[..., 1] < 0) & (dist > .024), iterations=3), iterations=5)
b = ((hd > 0) | front | (front.any() & ndimage.binary_dilation(front, iterations=40) & (part == names.index('Skirt')) & (dist < .03) & (np.abs(pos[..., 0]) < .024 + .0 * dist) & (pos[..., 1] < 0))) & cloth; px = np.linalg.norm(R['dx'], axis=2); lab = own & cloth
near = ndimage.distance_transform_edt(~lab, return_distances=False, return_indices=True); bx = b[tuple(near)]; din, dout = ndimage.distance_transform_edt(bx), ndimage.distance_transform_edt(~bx); sd = ndimage.gaussian_filter(np.where(bx, din - .5, .5 - dout), 1.2)
for n in ('Skirt', 'Cape'): m = part == names.index(n); print(n, 'gold share', round(float(b[m].mean()), 3), 'materials', dict(zip(*[x.tolist() for x in np.unique(mat[m], return_counts=True)])))
Image.fromarray((np.clip(sd + .5, 0, 1) * lab * 255 + .5).astype('u1')).save(P / 'work/Body_band.png'); np.savez(P / 'work/Body_bd.npz', sd=(sd * px * lab).astype('f4'), hook=ndimage.binary_opening(hook & own))
print('hooks share of the front', round(float(hook[part == names.index('Front')].mean()), 3))
