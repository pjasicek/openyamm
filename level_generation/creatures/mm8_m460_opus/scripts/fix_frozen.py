"""Once after the UVs: (1) both eyes use the UVs of the right eye, mirrored (the packer gave the left one 124 texels); (2) the dark lid of the armhole starts 112 mm from the middle: 56 triangles nearer to the neck are skin again.
Shape, weights and all other UVs stay as frozen. Keeps the first version as geo_*_first.npz / rig_first.npz."""
import shutil
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
W = Path(__file__).resolve().parents[1] / 'work'; FZ = W / 'frozen'
for f in (W / 'geo_Head.npz', W / 'geo_Body.npz', FZ / 'rig.npz'):
    b = f.with_name(f.stem + '_first.npz')
    if not b.exists(): shutil.copy(f, b)
z = dict(np.load(FZ / 'rig_first.npz')); names = [str(x) for x in z['parts']]; mats = [str(x) for x in z['mats']]
h = dict(np.load(W / 'geo_Head_first.npz')); a, b = (np.flatnonzero(h['part'] == names.index(f'Eye.{o}')) for o in 'LR'); A = h['v'][h['f'][a]] * [-1, 1, 1]; B = h['v'][h['f'][b]]; i, j = linear_sum_assignment(np.linalg.norm(A.mean(1)[:, None] - B.mean(1)[None], axis=2)); uv = h['uv'].copy()
for x, y in zip(i, j): c = np.linalg.norm(A[x][:, None] - B[y][None], axis=2); r, s = linear_sum_assignment(c); uv[a[x]][r] = 0; uv[a[x], r] = h['uv'][b[y], s]
h['uv'] = uv; np.savez(W / 'geo_Head.npz', **h)
g = dict(np.load(W / 'geo_Body_first.npz')); T = g['v'][g['f']]; k = g['lin'] & (g['part'] == names.index('Skin')) & (np.abs(T[:, :, 0]).mean(1) <= .112); g['lin'] = g['lin'] & ~k; g['mat'] = g['mat'].copy(); g['mat'][k] = mats.index('skin'); np.savez(W / 'geo_Body.npz', **g)
fid = g['fid'][k]; z['mat'] = z['mat'].copy(); z['mat'][fid] = mats.index('skin'); z['col'] = z['col'].copy(); z['col'][fid] = np.median(z['col'][z['mat'] == mats.index('skin')], 0); np.savez(FZ / 'rig.npz', **z); print('eyes share one piece', len(i), 'triangles; skin again', int(k.sum()), 'of', len(k))
