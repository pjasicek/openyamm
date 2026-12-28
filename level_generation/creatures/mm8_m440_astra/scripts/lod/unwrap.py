"""UVs of the far models: unwrap.py [1 2 3], run with claude_shared/xatlas_venv. Adds uv (v up) to work/lod/{body,club}_lod<i>.npz; the head gets half as much again, the unseen skin less."""
import sys
from pathlib import Path
import numpy as np, xatlas
P = Path(__file__).resolve().parents[2]; D = P / 'work/lod'; sys.path.insert(0, str(P / 'scripts/lod')); from unwrap_size import SIZE
for what in ('body', 'club'):
    for level in map(int, sys.argv[1:] or '123'):
        z = dict(np.load(D / f'{what}_lod{level}.npz')); px = SIZE[what][level]; f = z['f']; big = z['big'] if 'big' in z else np.zeros(len(f), bool); a = xatlas.Atlas(); sets = [np.flatnonzero(big), np.flatnonzero(~big)] if big.any() else [np.arange(len(f))]
        for i, s in enumerate(sets): vi, ix = np.unique(f[s], return_inverse=True); a.add_mesh((z['v'][vi] * (1500 if len(sets) == 2 and i == 0 else 1000)).astype('f4'), ix.reshape(-1, 3).astype('u4'))
        c = xatlas.ChartOptions(); c.max_iterations = 4; c.max_cost = 5.0; c.normal_seam_weight = 1.0; o = xatlas.PackOptions(); o.resolution = px; o.padding = 2; o.bruteForce = True; a.generate(chart_options=c, pack_options=o); uv = np.empty((len(f), 3, 2))
        for i, s in enumerate(sets): vm, idx, u = a[i]; ix = np.unique(f[s], return_inverse=True)[1].reshape(-1, 3); assert np.array_equal(vm[idx], ix); uv[s] = u[idx]
        print(what, level, px, 'charts', a.chart_count, 'fill', round(float(np.ravel(a.utilization)[0]), 3), 'atlases', a.atlas_count, flush=True); z.update(uv=uv); np.savez(D / f'{what}_lod{level}.npz', **z)
