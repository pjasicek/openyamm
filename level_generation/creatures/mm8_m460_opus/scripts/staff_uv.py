"""Staff: UVs with the shared tool -> work/geo_Staff.npz (v, f, uv, n per corner, part 0 gold 1 shaft 2 gem 3 blade per face; frame: y up the staff). blender -b -P staff_uv.py"""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; W_ = P / ('work/tmp/trial' if (P / 'work/tmp/TRIAL').exists() else 'work'); FZ = W_ / 'frozen'; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
z = np.load(FZ / 'staff.npz'); V, F, mat = z['v'].astype(float), z['f'], z['c']
bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('Staff'); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('Staff', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); assert len(me.polygons) == len(F)
me.attributes.new('mat', 'INT', 'FACE').data.foreach_set('value', mat.astype('i4')); g = o.vertex_groups.new(name='HI'); g.add([int(x) for x in np.unique(F[mat != 1])], 1., 'REPLACE'); rep = uv_atlas.unwrap(o, size=512, margin_px=2, cut_closed=True, head_groups=(), group_factors=dict(HI=1.6)); print('UV Staff', rep.get('charts_used'), rep.get('packer_used'), rep.get('use'), rep.get('fallbacks'))
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); m = np.array([x.value for x in me.attributes['mat'].data])
key = np.unique(np.c_[v[f].reshape(-1, 3).round(5), np.repeat(m, 3)], axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ar = np.linalg.norm(fn, axis=1); fu = fn / np.maximum(ar, 1e-14)[:, None]; at = [[] for _ in range(key.max() + 1)]; [at[key[i, c]].append(i) for i in range(len(f)) for c in range(3)]; n = np.empty((len(f), 3, 3))
for i in range(len(f)):
    for c in range(3): q = np.array(at[key[i, c]]); q = q[fu[q] @ fu[i] > (.5 if m[i] != 1 else -.2)]; s = fn[q].sum(0) if m[i] != 2 else fn[i]; l = np.linalg.norm(s); n[i, c] = s / l if l > 1e-14 else [0, 0, 1.]
np.savez(W_ / 'geo_Staff.npz', v=v, f=f, uv=uv[lp], n=n, part=m); print('GEO Staff', len(f), 'uv', uv.min(0), uv.max(0), np.bincount(m))
