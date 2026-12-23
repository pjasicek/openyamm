"""Step 3b: UVs of one texture set with claude_shared/uv_atlas.py (PartUV charts, seam pass, sparrow). uv.py <Head|Body>
Writes work/uv_<set>.blend, work/uv_<set>.json and work/geo_<set>.npz (v, f, n, uv per corner, part). FROZEN once painted."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; g = np.load(P / 'work/rig_split.npz'); PT = np.array([str(x) for x in g['parts']]); N = [str(x) for x in g['names']]; HEAD = ('Face', 'Hair', 'Eye.L', 'Eye.R'); fp = PT[g['part'][g['f'][:, 0]]]; hd = np.isin(fp, HEAD)
def make(name, k):
    f = g['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assert len(me.polygons) == len(f); return o, u, f
o, u, f = make(which, hd if which == 'Head' else ~hd); other = make('Other', ~hd if which == 'Head' else hd)[0]; W = g['w'][u]; part = PT[g['part'][u]]; v = g['v'][u]
for j in np.nonzero((W > 0).any(0))[0]:
    q = o.vertex_groups.new(name=N[j]); [q.add([int(i)], float(W[i, j]), 'REPLACE') for i in np.nonzero(W[:, j])[0]]
def group(n, m): q = o.vertex_groups.new(name=n); [q.add([int(i)], 1., 'REPLACE') for i in np.nonzero(m)[0]]
if which == 'Head': group('U_FACE', (part == 'Face') & (v[:, 1] < -.085) & (v[:, 2] > 1.565)); group('U_EYE', np.char.startswith(part, 'Eye')); fac = {'U_FACE': 1.55, 'U_EYE': 2.0}
else:
    hand = W[:, [i for i, n in enumerate(N) if 'Hand' in n or 'Finger' in n]].sum(1) > .5; inn = g['inner'][u] > 0; group('U_HAND', (part == 'Skin') & hand); group('U_CHEST', (part == 'Skin') & (np.abs(v[:, 0]) < .13) & (v[:, 1] < -.03) & (v[:, 2] > 1.05)); group('U_IN', inn); fac = {'U_HAND': 1.35, 'U_CHEST': 1.25, 'U_IN': .5}
bpy.context.view_layer.objects.active = o; o.select_set(True); rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=2, cut_closed=True, vis_objects=[other], group_factors=fac)
(P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); me = o.data; assert len(me.polygons) == len(f); c = np.array([me.vertices[i].co[:] for p in me.polygons for i in p.vertices]).reshape(-1, 3, 3); assert np.abs(c - g['v'][f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); np.savez(P / f'work/geo_{which}.npz', v=g['v'], f=f, n=g['nrm'][f], uv=uv, part=g['part'], inner=g['inner'])
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts')}, default=str)[:700]); bpy.data.objects.remove(other); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend'))
