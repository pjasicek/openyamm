"""Step 5 (prepared, NOT frozen before the lead's word): UVs of one texture set with claude_shared/uv_atlas.py. uv.py <Head|Body> [quick]
Head: face, neck, eyes (1K). Body: everything else (2K). Writes work/uv_<set>.blend, uv_<set>.json and work/geo_<set>.npz (rig vertex, uv and normal per corner, part per triangle). FROZEN once painted."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; g = np.load(P / 'work/rig.npz'); PN = np.array([str(x) for x in g['parts']]); N = [str(x) for x in g['names']]; F, V, W = g['f'], g['v'], g['w']; fp = PN[g['part'][F[:, 0]]]; hd = np.isin(fp, ('Skin', 'Eye.L', 'Eye.R')); mt = np.array([str(x) for x in g['mats']])[g['mat']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; S = 2048 if which == 'Body' else 1024
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assert len(me.polygons) == len(f); return o, u, f
k = hd if which == 'Head' else ~hd; o, u, f = make(which, k); other = make('Other', ~k)[0]; ix = np.full(len(V), -1); ix[u] = np.arange(len(u)); q_, m_ = fp[k], mt[k]; v = V[u]
for j in np.nonzero((W[u] > 0).any(0))[0]:
    q = o.vertex_groups.new(name=N[j]); [q.add([int(i)], float(W[u][i, j]), 'REPLACE') for i in np.nonzero(W[u][:, j])[0]]
def group(n, faces, extra=None): r = np.zeros(len(u), bool); r[ix[f[faces]].ravel()] = True; r &= True if extra is None else extra; q = o.vertex_groups.new(name=n); [q.add([int(i)], 1., 'REPLACE') for i in np.nonzero(r)[0]]; print('group', n, int(r.sum()))
if which == 'Head': group('U_FACE', q_ == 'Skin', (v[:, 1] < -.055) & (v[:, 2] > 1.42)); group('U_EYE', np.char.startswith(q_, 'Eye')); fac = {'U_FACE': 1.55, 'U_EYE': 2.0}
else: group('U_CHEST', q_ == 'Tunic', (v[:, 1] < -.03) & (v[:, 2] > .97) & (v[:, 2] < 1.25) & (np.abs(v[:, 0]) < .12)); group('U_FINE', np.isin(q_, ('Buckle', 'Gorget', 'Hand.R', 'Helmet'))); group('U_LOW', (m_ == 'dark') | np.char.startswith(q_, 'Sole') | (q_ == 'Thighs')); fac = {'U_CHEST': 1.3, 'U_FINE': 1.15, 'U_LOW': .5}      # the white tree gets the most
bpy.context.view_layer.objects.active = o; o.select_set(True); rep = uv_atlas.unwrap(o, size=S, margin_px=4 if which == 'Body' else 2, cut_closed=True, vis_objects=[other], group_factors=fac, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
(P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); me = o.data; assert len(me.polygons) == len(f); c = np.array([me.vertices[i].co[:] for p in me.polygons for i in p.vertices]).reshape(-1, 3, 3); assert np.abs(c - V[f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); np.savez(P / f'work/geo_{which}.npz', v=V, f=f, n=g['n'][f], uv=uv, part=q_, tri=np.nonzero(k)[0])
a3 = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1); a2 = np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
for x in np.unique(q_): m = q_ == x; print(f'  {x:11s} {S * (a2[m].sum() / a3[m].sum()) ** .5:6.0f} px per metre')
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts')}, default=str)[:700]); bpy.data.objects.remove(other); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend'))
