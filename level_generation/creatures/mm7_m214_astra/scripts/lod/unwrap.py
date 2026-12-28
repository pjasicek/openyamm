"""UVs of the far models: unwrap.py [1 2 3], run with claude_shared/xatlas_venv. Adds uv (v up) and head to work/lod/lod<i>.npz."""
import sys
from pathlib import Path
import numpy as np, xatlas
P = Path(__file__).resolve().parents[2]; D = P / 'work/lod'; SIZE = {1: (1024, 512), 2: (512, 256), 3: (256, 256)}; g = np.load(P / 'work/frozen/rig.npz', allow_pickle=True); PT = np.array([str(x) for x in g['parts']])[g['part']][g['f'][:, 0]]
for level in map(int, sys.argv[1:] or '123'):
    z = dict(np.load(D / f'lod{level}.npz')); px = SIZE[level]; uv = np.empty((len(z['f']), 3, 2)); head = PT[z['own']] == 'Head'
    for h in (0, 1):
        t = z['f'][head == h]; vi, ix = np.unique(t, return_inverse=True); ix = ix.reshape(-1, 3); a = xatlas.Atlas(); a.add_mesh((z['v'][vi] * 1000).astype('f4'), ix.astype('u4')); c = xatlas.ChartOptions(); c.max_iterations = 4; c.max_cost = 4.0; c.normal_seam_weight = 1.0; o = xatlas.PackOptions(); o.resolution = px[h]; o.padding = 2; o.bruteForce = True; a.generate(chart_options=c, pack_options=o)
        vm, idx, u = a[0]; assert np.array_equal(vm[idx], ix); uv[head == h] = u[idx]; print('lod', level, ('body', 'head')[h], px[h], 'charts', a.chart_count, 'fill', round(float(np.ravel(a.utilization)[0]), 3), 'atlases', a.atlas_count, flush=True)
    z.update(uv=uv, head=head.astype(int)); np.savez(D / f'lod{level}.npz', **z)
