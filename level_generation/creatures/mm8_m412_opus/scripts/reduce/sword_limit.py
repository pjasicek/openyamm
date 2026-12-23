"""Blender: sword_limit.py -- <cutlass.glb> <mm> <degrees>: per piece of LOD0 the fewest triangles whose surface stays within so many millimetres (both ways) and whose normals stay within the angle (95 % of the area)."""
import bpy, sys; from pathlib import Path; import numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'mm7_m246_opus/scripts/reduce')); import glb
src, mm, deg = sys.argv[sys.argv.index('--') + 1:]; mm = float(mm) / 1000; cs = np.cos(np.radians(float(deg))); d, B = glb.load(src); p = d['meshes'][0]['primitives'][0]; X = glb.acc(d, B, p['attributes']['POSITION']).astype(float); F = glb.acc(d, B, p['indices']).reshape(-1, 3).astype(int); u, w = np.unique(X.round(6), axis=0, return_inverse=True); T = w.reshape(-1)[F]; par = np.arange(len(u))
def root(i):
    while par[i] != i: i = par[i]
    return i
for t in T:
    for a in t[1:]: par[root(a)] = root(t[0])
L = np.array([root(t[0]) for t in T]); r = np.random.default_rng(1)
def pts(v, t, n=3000):
    q = v[t]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); a = np.linalg.norm(c, axis=1); i = r.choice(len(t), n, p=a / a.sum()); x, y = r.random(n), r.random(n); s = x + y > 1; x[s], y[s] = 1 - x[s], 1 - y[s]; return (q[i] * np.stack([1 - x - y, x, y], 1)[..., None]).sum(1), c[i] / a[i][:, None]
def far(a, b):
    P, N = pts(*a); t = BVHTree.FromPolygons(a and b[0].tolist(), b[1].tolist()); h = [t.find_nearest(Vector(x)) for x in P]; D = np.array([x[3] for x in h]); return D.max(), np.percentile((np.array([x[1][:] for x in h]) * N).sum(1), 5)
total = 0
for k in sorted(set(L.tolist()), key=lambda k: -np.linalg.norm(np.ptp(u[T[L == k]].reshape(-1, 3), axis=0))):
    f = T[L == k]; q, i = np.unique(f, return_inverse=True); f = i.reshape(-1, 3); m = bpy.data.meshes.new('s'); m.from_pydata(u[q].tolist(), [], f.tolist()); o = bpy.data.objects.new('s', m); bpy.context.scene.collection.objects.link(o); x = o.modifiers.new('d', 'DECIMATE'); best = len(f)
    for n in range(len(f) - 6, 11, -6):
        x.ratio = n / len(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v = np.array([y.co[:] for y in e.vertices]); t = np.array([y.vertices[:] for y in e.loop_triangles]); o.to_mesh_clear(); a, b = far((u[q], f), (v, t)), far((v, t), (u[q], f))
        if max(a[0], b[0]) > mm or min(a[1], b[1]) < cs: break
        best = len(t)
    print('LIMIT piece', len(f), '->', best); total += best
print('LIMIT total', len(T), '->', total)
