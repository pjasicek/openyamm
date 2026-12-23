"""LODs of the sword (UVs kept): work/sword_lods.npz, read by export.py. Blender."""
import bpy; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); q = np.load(P / 'work/geo_Sword.npz'); uv = np.zeros((len(g['sf']), 3, 2)); uv[q['fid']] = q['uv']; out = {}
ax = np.linalg.eigh(np.cov(g['sv'].T))[1][:, 0]      # the blade's thin direction
def seen(v, f): c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) @ ax; return np.array([c[c > 0].sum(), -c[c < 0].sum()]) / 2
FULL = seen(g['sv'], g['sf'])
def one(k, n):
    m = bpy.data.meshes.new('s'); m.from_pydata(g['sv'].tolist(), [], g['sf'].tolist()); l = m.uv_layers.new(); l.data.foreach_set('uv', uv.reshape(-1)); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.normals_split_custom_set(g['sw_n'].reshape(-1, 3)); o = bpy.data.objects.new('s', m); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = n / len(g['sf']); d.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); T = [t for t in e.loop_triangles]; f = np.array([t.vertices[:] for t in T]); v = np.array([x.co[:] for x in e.vertices]); li = np.array([t.loops[:] for t in T]); u = np.array([x.uv[:] for x in e.uv_layers[0].data])[li]; nn = np.array([x.vector[:] for x in e.corner_normals])[li]
    a = v[f]; fl = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ok = np.linalg.norm(fl, axis=1) > 1e-9; f, u, nn, fl = f[ok], u[ok], nn[ok], fl[ok]; fl /= np.linalg.norm(fl, axis=1)[:, None]; bad = np.linalg.norm(nn, axis=2) < .5; nn[bad] = np.repeat(fl[:, None], 3, 1)[bad]; out.update({f'v{k}': v, f'f{k}': f, f'u{k}': u, f'n{k}': nn}); r = seen(v, f) / FULL; print('SWORD LOD', k, len(f), 'flat side drawn', r.round(3)); o.to_mesh_clear(); bpy.data.objects.remove(o); return r.min()
for k, n in ((1, 250), (2, 110), (3, 44)):
    while one(k, n) < .93 and n < 400: n += 10
np.savez(P / 'work/sword_lods.npz', **out)
