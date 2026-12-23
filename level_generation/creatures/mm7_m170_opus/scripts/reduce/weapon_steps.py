"""Blender: weapon_steps.py -- <weapon.glb> <steps.npz>: every connected piece of a rigid weapon's LOD0, reduced alone in steps of .8 (Blender's collapse; it carries UVs and split normals along). Keys <piece>|<triangles>|p/n/u: corners. Read by weapon_lods.py."""
import bpy, sys; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from glb import Glb
src, out = sys.argv[sys.argv.index('--') + 1:]; g = Glb(src); p = g.d['meshes'][0]['primitives'][0]; X, NN, U = (g.acc(p['attributes'][k]).astype(float) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); F = g.acc(p['indices']).reshape(-1, 3).astype(int); u, w = np.unique(X.round(6), axis=0, return_inverse=True); T = w.reshape(-1)[F]; par = np.arange(len(u))
def root(i):
    while par[i] != i: i = par[i]
    return i
for t in T:
    for a in t[1:]: par[root(a)] = root(t[0])
L = np.array([root(t[0]) for t in T]); R = {}
def dec(sel, ratio):
    f = T[sel]; q, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); m = bpy.data.meshes.new('s'); m.from_pydata(u[q].tolist(), [], f.tolist()); l = m.uv_layers.new(); l.data.foreach_set('uv', U[F[sel]].reshape(-1)); m.polygons.foreach_set('use_smooth', [True] * len(f)); m.normals_split_custom_set(NN[F[sel]].reshape(-1, 3).tolist()); o = bpy.data.objects.new('s', m); bpy.context.scene.collection.objects.link(o)
    if ratio < 1: x = o.modifiers.new('d', 'DECIMATE'); x.ratio = ratio; x.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); z = list(e.loop_triangles); v = np.array([x.co[:] for x in e.vertices]).reshape(-1, 3); t = np.array([x.vertices[:] for x in z], int).reshape(-1, 3); li = np.array([x.loops[:] for x in z], int).reshape(-1, 3); uv = np.array([x.uv[:] for x in e.uv_layers[0].data])[li]; nn = np.array([x.vector[:] for x in e.corner_normals])[li]; a = v[t]; fl = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); s = np.linalg.norm(fl, axis=1); ok = s > 1e-9; fl = fl[ok] / s[ok, None]; nn = nn[ok]; bad = (np.linalg.norm(nn, axis=2) < .5) | (np.einsum('fkx,fx->fk', nn, fl) < .05); nn[bad] = np.repeat(fl[:, None], 3, 1)[bad]
    o.to_mesh_clear(); bpy.data.objects.remove(o); return a[ok], nn, uv[ok]
for i, k in enumerate(sorted(set(L.tolist()), key=lambda k: -(L == k).sum())):
    s = L == k; n = int(s.sum()); r = 1.
    while r * n >= 3:
        if r == 1: a, b, c = X[F[s]], NN[F[s]], U[F[s]]
        else: a, b, c = dec(s, r)
        if len(a): R[f'{i}|{len(a)}|p'], R[f'{i}|{len(a)}|n'], R[f'{i}|{len(a)}|u'] = a, b, c
        r *= .8
np.savez(out, **R); print('STEPS', {i: sorted({int(k.split('|')[1]) for k in R if k.startswith(f'{i}|')}) for i in range(len(set(L.tolist())))})
