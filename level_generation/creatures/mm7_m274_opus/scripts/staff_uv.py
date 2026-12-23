"""Staff: UVs with the shared tool -> work/geo_Staff.npz (v, f, uv, n per corner, part 0 wood 1 gold 2 ruby per face). blender -b -P staff_uv.py"""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
z = np.load(P / 'work/frozen/staff.npz'); V, F, C = z['Staff|v'].astype(float), z['Staff|f'], z['Staff|c']; mat = np.where(C[:, 0] > .5, np.where(C[:, 1] < .1, 2, 1), 0)
bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('Staff'); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('Staff', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
for n, v in (('mat', mat), ('fid', np.arange(len(F)))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
g = o.vertex_groups.new(name='HI'); g.add([int(x) for x in np.unique(F[mat > 0])], 1., 'REPLACE'); rep = uv_atlas.unwrap(o, size=512, margin_px=2, cut_closed=True, head_groups=(), group_factors=dict(HI=1.7)); print('UV Staff', rep.get('charts_used'), rep.get('packer_used'), rep.get('use'), rep.get('fallbacks'))
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); m = np.array([x.value for x in me.attributes['mat'].data])
key = np.unique(np.c_[v[f].reshape(-1, 3).round(6), np.repeat(m, 3)], axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); vn = np.zeros((key.max() + 1, 3)); [np.add.at(vn, key[:, c], fn) for c in range(3)]; n = vn[key]; n[m == 2] = fn[m == 2][:, None]; ln = np.linalg.norm(n, axis=2, keepdims=True); n = np.where(ln > 1e-14, n / np.maximum(ln, 1e-14), [0, 1., 0])
np.savez(P / 'work/geo_Staff.npz', v=v, f=f, uv=uv[lp], n=n, part=m); print('GEO Staff', len(f), 'uv', uv.min(0), uv.max(0), np.bincount(m))
