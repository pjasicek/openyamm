"""belly_maps.py: lays the new normals and AO of the belly into work/Body_normal.png and Body_ao.png, only on the triangles belly_low.py changed; the narrow cuts darken the AO from the depth of the detailed plate. Starts from work/belly/base/."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import raster
Image.MAX_IMAGE_PIXELS = None; P = Path(__file__).resolve().parents[1]; B = P / 'work/belly'; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
R = raster.load('Body', 2048); ch = np.load(B / 'moved.npz')['changed']; own = R['face'] >= 0; m = own & ch[np.maximum(R['face'], 0)]; m = nd.binary_dilation(m, iterations=5) & (m | ~own); np.save(B / 'mask.npy', m); pos = R['pos']; near = nd.distance_transform_edt(~own, return_distances=False, return_indices=True); pos = pos[tuple(near)]
a, b = (np.asarray(Image.open(f).convert('RGB')) for f in (B / 'base/Body_normal.png', B / 'normal.png')); mm = np.kron(m, np.ones((2, 2), bool)); v = b.astype('f4') / 127.5 - 1; mm &= (np.linalg.norm(v, axis=2) > .6) & (v[..., 2] > .15); o = a.copy(); o[mm] = b[mm]; Image.fromarray(o).save(P / 'work/Body_normal.png')
d = np.load(B / 'depth.npz'); D = np.where(np.isnan(d['D']), np.nanmedian(d['D']), d['D']); cav = np.clip((nd.gaussian_filter(D, 5) - nd.gaussian_filter(D, .8)) / .0030, 0, 1) * ss(1.028, 1.050, d['Z'])[:, None] * ss(1.262, 1.240, d['Z'])[:, None] * ss(.108, .088, np.abs(d['X']))[None]      # only the belly: on the flank the depth from the front is a slope, not a cut
assert cav[:, np.abs(d['X']) > .11].max() == 0
c = nd.map_coordinates(cav, [(pos[..., 2] - d['Z'][0]) / .001, (pos[..., 0] - d['X'][0]) / .001], order=1, mode='constant'); w = m * ss(1.036, 1.052, pos[..., 2]); x, y = (np.asarray(Image.open(f).convert('L'), 'f4') for f in (B / 'base/Body_ao.png', B / 'ao.png')); y = y * (1 - .55 * c); r = x * (1 - w) + y * w; Image.fromarray(np.where(w > 0, r + .5, x).clip(0, 255).astype('u1')).save(P / 'work/Body_ao.png'); np.save(B / 'cav.npy', c.astype('f4'))
print('BELLY MAPS texels', int(m.sum()), 'normal differs outside', int(((o != a).any(2) & ~np.kron(m, np.ones((2, 2), bool))).sum()))
