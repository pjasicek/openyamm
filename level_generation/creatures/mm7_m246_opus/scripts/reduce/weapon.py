"""Blender: weapon.py -- <before.glb> <plan.json> <out.glb>: far levels of a held weapon, reduced piece by piece from its LOD0 so that a thin blade is not paid for by a round pommel. UVs, materials, LOD0 stay.
plan: {"1": {"<piece>": triangles}, ...}; pieces are numbered as printed (connected parts of LOD0, largest box first), "floor": lowest share of the flat side that has to stay drawn."""
import bpy, json, sys; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb
src, plan, out = sys.argv[sys.argv.index('--') + 1:]; d, B = glb.load(src); plan = json.loads(Path(plan).read_text()); base = d['meshes'][0]; assert len(base['primitives']) == 1; p = base['primitives'][0]; at = p['attributes']; assert set(at) <= {'POSITION', 'NORMAL', 'TEXCOORD_0'}, at
X, NN, U = (glb.acc(d, B, at[k]).astype(float) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); F = glb.acc(d, B, p['indices']).reshape(-1, 3).astype(int); u, w = np.unique(X.round(6), axis=0, return_inverse=True); w = w.reshape(-1); T = w[F]; par = np.arange(len(u))
def root(i):
    while par[i] != i: i = par[i]
    return i
for t in T:
    for a in t[1:]: par[root(a)] = root(t[0])
L = np.array([root(t[0]) for t in T]); keys = sorted(set(L.tolist()), key=lambda k: -np.linalg.norm(np.ptp(u[T[L == k]].reshape(-1, 3), axis=0))); ax = np.linalg.eigh(np.cov(X.T))[1][:, 0]
def seen(v, f): c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) @ ax; return np.array([c[c > 0].sum(), -c[c < 0].sum()]) / 2
for i, k in enumerate(keys): x = u[T[L == k]].reshape(-1, 3); print('PIECE', i, 'triangles', int((L == k).sum()), 'box', x.min(0).round(3), x.max(0).round(3))
def dec(sel, n):
    f = T[sel]; q, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); m = bpy.data.meshes.new('s'); m.from_pydata(u[q].tolist(), [], f.tolist()); l = m.uv_layers.new(); l.data.foreach_set('uv', U[F[sel]].reshape(-1)); m.polygons.foreach_set('use_smooth', [True] * len(f)); m.normals_split_custom_set(NN[F[sel]].reshape(-1, 3).tolist()); o = bpy.data.objects.new('s', m); bpy.context.scene.collection.objects.link(o)
    if n < len(f): x = o.modifiers.new('d', 'DECIMATE'); x.ratio = n / len(f); x.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); g = list(e.loop_triangles); v = np.array([x.co[:] for x in e.vertices]); t = np.array([x.vertices[:] for x in g]); li = np.array([x.loops[:] for x in g]); uv = np.array([x.uv[:] for x in e.uv_layers[0].data])[li]; nn = np.array([x.vector[:] for x in e.corner_normals])[li]; a = v[t]; fl = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ok = np.linalg.norm(fl, axis=1) > 1e-10; fl = fl[ok] / np.linalg.norm(fl[ok], axis=1)[:, None]; nn = nn[ok]; bad = (np.linalg.norm(nn, axis=2) < .5) | (np.einsum('fkx,fx->fk', nn, fl) < .05); nn[bad] = np.repeat(fl[:, None], 3, 1)[bad]
    r = seen(v, t) / seen(u, T[sel]); o.to_mesh_clear(); bpy.data.objects.remove(o); return a[ok], nn, uv[ok], r
lods = [d['meshes'][i] for i in base['extras']['openyamm_lods']]; FULL = seen(u, T)
for m in lods:
    q = plan.get(m['name'][-1]); 
    if not q: continue
    P = [dec(L == k, q.get(str(i), 10 ** 6)) for i, k in enumerate(keys)]; C = np.concatenate([np.c_[a.reshape(-1, 3), n.reshape(-1, 3), t.reshape(-1, 2)] for a, n, t, _ in P]).astype('<f4'); C[:, 3:6] /= np.linalg.norm(C[:, 3:6], axis=1)[:, None]; o, i = np.unique(C.round(6), axis=0, return_inverse=True); y = m['primitives'][0]; full = sum((seen(a.reshape(-1, 3), np.arange(len(a) * 3).reshape(-1, 3)) for a, *_ in P)) / FULL
    print('LEVEL', m['name'], len(C) // 3, 'flat side drawn', full.round(3), 'per piece', [(len(a), r.round(2).tolist()) for a, _, _, r in P])
    y['attributes'] = {'POSITION': glb.add(d, B, o[:, :3], 5126, 'VEC3', True), 'NORMAL': glb.add(d, B, o[:, 3:6], 5126, 'VEC3'), 'TEXCOORD_0': glb.add(d, B, o[:, 6:], 5126, 'VEC2')}; y['indices'] = glb.add(d, B, i.reshape(-1)[:, None], 5123, 'SCALAR')
glb.save(out, d, B)
