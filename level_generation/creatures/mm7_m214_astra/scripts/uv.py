"""Step 5 (prepared, NOT frozen before the lead's word): UVs of one texture set with claude_shared/uv_atlas.py. uv.py <Head|Body> [quick]
Head: face, neck, eyes (1K). Body: everything else (2K). Writes work/uv_<set>.blend, uv_<set>.json and work/geo_<set>.npz (rig vertex, uv and normal per corner, part per triangle). FROZEN once painted."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; g = np.load(P / 'work/rig.npz'); PN = np.array([str(x) for x in g['parts']]); N = [str(x) for x in g['names']]; F, V, W = g['f'], g['v'], g['w']; fp = PN[g['part'][F[:, 0]]]; mt = np.array([str(x) for x in g['mats']])[g['mat']]
hd = np.isin(mt, ['Ear','Eye','Face','Hair','Lash','Limbus','Lip','Iris','Pupil','Neck'])
assert not (P/f'work/maps/m214_basecolor.png').exists(), 'layout frozen'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; S = 2048 if which == 'Body' else 1024
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assert len(me.polygons) == len(f); return o, u, f
k = hd if which == 'Head' else ~hd; o, u, f = make(which, k); other = make('Other', ~k)[0]; ix = np.full(len(V), -1); ix[u] = np.arange(len(u)); q_, m_ = fp[k], mt[k]; v = V[u]
for j in np.nonzero((W[u] > 0).any(0))[0]:
    q = o.vertex_groups.new(name=N[j]); [q.add([int(i)], float(W[u][i, j]), 'REPLACE') for i in np.nonzero(W[u][:, j])[0]]
fac={}
bpy.context.view_layer.objects.active = o; o.select_set(True); rep = uv_atlas.unwrap(o, size=S, margin_px=2, cut_closed=True, vis_objects=[other], group_factors=fac, sparrow_runs=2, sparrow_seconds=35)
(P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); me = o.data; assert len(me.polygons) == len(f); c = np.array([me.vertices[i].co[:] for p in me.polygons for i in p.vertices]).reshape(-1, 3, 3); assert np.abs(c - V[f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); np.savez(P / f'work/geo_{which}.npz', v=V, f=f, n=g['n'][f], uv=uv, part=q_, tri=np.nonzero(k)[0])
a3 = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1); a2 = np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
for x in np.unique(q_): m = q_ == x; print(f'  {x:11s} {S * (a2[m].sum() / a3[m].sum()) ** .5:6.0f} px per metre')
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts')}, default=str)[:700]); assert not rep['fallbacks']; bpy.data.objects.remove(other); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend'))
