"""UVs of one set with claude_shared/uv_atlas.py (PartUV charts, seam pass, sparrow): blender -b -P uv.py -- <Head|Body|Bow> [json options]. Writes work/uv2/trial_<set>.npz (uv per corner, v up) and uv_<set>.json; frozen by freeze.py"""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; U = P / 'work/uv2'; assert not (U / 'FROZEN').exists(), 'these UVs are frozen'
FAC = dict(Head={1: 1.25, 2: 2., 3: .34, 4: .88, 5: .42}, Body={1: 1.2, 2: 1.15, 3: .30, 4: .8, 5: .42}, Bow={3: .4, 5: .6})[which]; S = dict(Head=1024, Body=2048, Bow=1024)[which]
bpy.ops.wm.read_factory_settings(use_empty=True); d = np.load(U / f'in_{which}.npz'); v, f, g, pt = d['v'], d['f'], d['group'], d['part']; me = bpy.data.meshes.new(which); me.from_pydata(v.tolist(), [], f.tolist()); assert len(me.polygons) == len(f); o = bpy.data.objects.new(which, me); bpy.context.scene.collection.objects.link(o)
share = {}      # vertex weight = share of the triangles round it that belong to the group
n = np.zeros(len(v)); np.add.at(n, f.ravel(), 1)
for k in FAC: w = np.zeros(len(v)); np.add.at(w, f[g == k].ravel(), 1); w /= np.maximum(n, 1); q = o.vertex_groups.new(name=f'U_{k}'); [q.add([int(i)], float(w[i]), 'REPLACE') for i in np.nonzero(w)[0]]
vis = d['vis'].astype(float) + .02
c = v[f].mean(1)
if which == 'Head': m = (pt == 'Skin') & (c[:, 1] < -.05); vis[m] = np.maximum(vis[m], .4) * 6      # no seam across the face
else: m = c[:, 1] < 0; vis[m] *= 2
opt = {**dict(seam_stretch=1.45, max_stretch=1.35, max_edge_stretch=4., seam_rounds=10, sparrow_seconds=60, sparrow_runs=5), **(json.loads(a[1]) if len(a) > 1 else {})}
bpy.context.view_layer.objects.active = o; o.select_set(True); rep = uv_atlas.unwrap(o, size=S, margin_px=dict(Head=2, Body=4, Bow=3)[which], cut_closed=True, vis=vis, weld=0, group_factors={f'U_{k}': x for k, x in FAC.items()}, **opt)
me = o.data; e = np.array([me.vertices[i].co[:] for p in me.polygons for i in p.vertices]).reshape(-1, 3, 3); assert np.abs(e - v[f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); np.savez(U / f'trial_{which}.npz', uv=uv, src=d['src']); (U / f'uv_{which}.json').write_text(json.dumps(rep, default=str, indent=1))
x = v[f]; a3 = np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1); a2 = np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1])); px = S * np.sqrt(a2 / np.maximum(a3, 1e-15)); od = np.argsort(px); med = lambda m: (lambda i, w: px[i][np.searchsorted(np.cumsum(w), w.sum() / 2)])(od[m[od]], a3[od[m[od]]]); real = 1.0261
for y in dict.fromkeys(pt): m = pt == y; print(f'  {y:11s} {med(m) / real:6.0f} px per metre in the game, unhidden {med(m & ~np.isin(g, (3, 5))) / real if (m & ~np.isin(g, (3, 5))).any() else 0:6.0f}')
print('UV', which, 'use', round(a2.sum() / 2, 3), 'median px/m all', round(med(g > -1) / real), 'seen', round(med(~np.isin(g, (3, 5))) / real), 'smallest', float(a2.min()), json.dumps({k_: v_ for k_, v_ in rep.items() if k_ in ('charts_used', 'packer_used', 'fallbacks', 'charts', 'use')}, default=str)[:600])
