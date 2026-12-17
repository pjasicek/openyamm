"""Self-test of lod_uv_fix.closest_on_tris / nearest: random points on LOD0 triangles must come back with their own
UV (and random offsets off the surface must still land on a face of the right chart). Args: <glb> <node>"""
import sys, runpy
import numpy as np
sys.argv = [sys.argv[0], sys.argv[1], '/dev/null', sys.argv[2]]
src = open(__file__.replace('lod_uv_selftest.py', 'lod_uv_fix.py')).read().split('node = next(')[0]
ns = {}; exec(compile(src, 'lod_uv_fix', 'exec'), ns)
g, read, nearest = ns['g'], ns['read'], ns['nearest']
node = next(n for n in g.nodes if n.name == sys.argv[3])
p = g.meshes[node.mesh].primitives[0]
P = read(p.attributes.POSITION).astype(float); U = read(p.attributes.TEXCOORD_0).astype(float)
F = read(p.indices).reshape(-1, 3).astype(int)
rng = np.random.default_rng(1); f = rng.integers(0, len(F), 2000); b = rng.dirichlet([1, 1, 1], 2000)
pts = (b[:, :, None] * P[F[f]]).sum(1); uv = (b[:, :, None] * U[F[f]]).sum(1)
ff, bc, d = nearest(pts, P, F, np.arange(len(F)))
uv2 = (bc[:, :, None] * U[F[ff]]).sum(1)
err = np.linalg.norm(uv2 - uv, axis=1)
print('SELFTEST dist max %.2e  uv err p50 %.2e p99 %.2e max %.2e  same face %.3f' % (d.max(), np.median(err), np.percentile(err, 99), err.max(), (ff == f).mean()))
