"""far_uv.py [levels]: own charts for each far level (xatlas_venv) -> work/reduce/uv_<level>.npz: uv (F,3,2), v up, and the texture size. The head gets HEAD times the density of the rest."""
import sys
from pathlib import Path
import numpy as np, xatlas
O = Path(__file__).resolve().parents[1] / 'work/reduce'; SIZE = {'1': 1024, '2': 512, '3': 256, 'w1': 512, 'w2': 256, 'w3': 128}; HEAD = dict(Skull=1.5, Jaw=1.35, Teeth=1.4, Eye=1.6, Pearl=.8, Core=.35, SkirtIn=.35, Niche=.5, NeckPad=.5, Plug=.4, Under=.4, CoifIn=.5, Throat=.6, Tier=1.)
SIZE.update({k + 'b': SIZE[k] for k in '123'})
for l in sys.argv[1:] or ('1', '2', '3', 'w1', 'w2', 'w3'):
    z = np.load(O / f'geo_{l}.npz'); lab = np.array([x.split('.')[0] for x in z['lab'].astype(str)]); full = z['lab'].astype(str); v, f = z['v'], z['f']; key = np.unique(full, return_inverse=True)[1]; k = np.array([HEAD.get(x, 1.) for x in lab])
    pairs, inv = np.unique(np.c_[f.ravel(), np.repeat(key, 3)], axis=0, return_inverse=True); sc = np.ones(len(pairs)); sc[inv.reshape(-1)] = np.repeat(k, 3); x = v[pairs[:, 0]] * sc[:, None] + pairs[:, 1:2] * [0, 0, 5.]; g = inv.reshape(-1, 3); N = SIZE[l]
    A = xatlas.Atlas(); A.add_mesh(x.astype('f4'), g.astype('u4')); c = xatlas.ChartOptions(); c.max_cost = 3.; c.normal_deviation_weight = 1.2; p = xatlas.PackOptions(); p.resolution = N; p.padding = 2 if N > 600 else 1; p.bilinear = True; p.rotate_charts = True; p.bruteForce = True
    lo, hi = 20., 4000.
    for _ in range(14):
        t = (lo * hi) ** .5; p.texels_per_unit = t; B = xatlas.Atlas(); B.add_mesh(x.astype('f4'), g.astype('u4')); B.generate(c, p); ok = B.atlas_count == 1 and max(B.width, B.height) <= N; lo, hi = (t, hi) if ok else (lo, t); A = B if ok else A
    vm, idx, uv = A[0]; assert len(idx) == len(f) and np.allclose(x[vm[idx]], x[g], atol=1e-3); u = uv[idx].astype(float) * [A.width, A.height] / N; u[..., 1] = 1 - u[..., 1]; a = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1]) * (u[:, 2, 0] - u[:, 0, 0])).sum() / 2
    np.savez(O / f'uv_{l}.npz', uv=u, size=N); print(l, 'charts', A.chart_count, 'size', N, f'filled {a:.2f}', f'{1000 / lo:.2f} mm per texel', 'range', u.min().round(4), u.max().round(4))
