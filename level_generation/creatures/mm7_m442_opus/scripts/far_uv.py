"""Far models, step 2: far_uv.py <2|3>: UVs of their own (claude_shared/uv_atlas.py), the face twice as large as the rest. work/lod/far<level>.npz -> work/lod/uv<level>.npz (uv)."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
lv = sys.argv[sys.argv.index('--') + 1]; q = np.load(P / f'work/lod/far{lv}.npz'); V, F = q['v'], q['f']; fam = np.array([str(x) for x in q['fams']])[q['fam']]; bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('Far'); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new('Far', me); bpy.context.scene.collection.objects.link(o); assert len(me.polygons) == len(F); bpy.context.view_layer.objects.active = o; o.select_set(True); a = me.attributes.new('fid', 'INT', 'FACE'); a.data.foreach_set('value', np.arange(len(F))); ce = V[F].mean(1)
def group(name, k): g = o.vertex_groups.new(name=name); g.add([int(i) for i in np.unique(F[k])], 1., 'REPLACE'); return name
gf = {group('FACE', (fam == 'Eye') | (fam == 'Skin') & (ce[:, 1] < -.05) & (ce[:, 2] > 1.38)): 2.2, group('EARS', (fam == 'Skin') & (np.abs(ce[:, 0]) > .07) & (ce[:, 2] > 1.38)): 1.4}
rep = uv_atlas.unwrap(o, size=dict([('2', 1024), ('3', 512)])[lv], margin_px=2, cut_closed=True, group_factors=gf, sparrow_seconds=25, sparrow_runs=4); print('UV far', lv, {k: rep[k] for k in ('charts', 'use', 'packer_used', 'fallbacks')})
me = o.data; fid = np.array([x.value for x in me.attributes['fid'].data]); u = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2); co = np.array([v.co[:] for v in me.vertices]); UV = np.zeros((len(F), 3, 2)); assert sorted(fid.tolist()) == list(range(len(F)))
for i, p in enumerate(me.polygons): z = co[list(p.vertices)]; t = V[F[fid[i]]]; d = np.linalg.norm(t[:, None] - z[None], axis=2); UV[fid[i]] = u[np.array(p.loop_indices)[d.argmin(1)]]
np.savez(P / f'work/lod/uv{lv}.npz', uv=UV, f=F); print('FAR UV', lv, len(F))
