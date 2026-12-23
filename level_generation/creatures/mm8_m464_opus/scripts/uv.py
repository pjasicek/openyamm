"""Step 5b: UVs of one texture set with claude_shared/uv_atlas.py (PartUV charts, seam pass, sparrow, 4 px margin): uv.py -- <Head|Body>
Writes work/uv_<set>.json and work/geo_<set>.npz (f, uv per corner). FROZEN once painted: copies in work/frozen/."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; assert not (P / f'work/frozen/geo_{which}.npz').exists(), 'the layout is frozen'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; g = np.load(P / 'work/final.npz'); PT = np.array([str(x) for x in g['parts']]); N = [str(x) for x in g['names']]; fp = PT[g['part'][g['f'][:, 0]]]; hd = np.isin(fp, ('Head', 'Hair', 'Eye.L', 'Eye.R'))
def make(name, k):
    f = g['f'][k]; key = f + len(g['v']) * g['stripe'][k][:, None]; u, i = np.unique(key, return_inverse=True); u = u % len(g['v']); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assert len(me.polygons) == len(f); return o, u, f, i.reshape(-1, 3)
sel = hd if which == 'Head' else ~hd; o, u, f, i = make(which, sel); other = make('Other', ~sel)[0]; W = g['w'][u]; d = np.zeros(len(u)); d[i.ravel()] = np.repeat(g['dens'][sel], 3)
for j in np.nonzero((W > 0).any(0))[0]:
    q = o.vertex_groups.new(name=N[j]); [q.add([int(x)], float(W[x, j]), 'REPLACE') for x in np.nonzero(W[:, j])[0]]
fac = {}
for x in np.unique(d):
    n = f'U_{x:.2f}'; q = o.vertex_groups.new(name=n); [q.add([int(y)], 1., 'REPLACE') for y in np.flatnonzero(d == x)]; fac[n] = float(x)
print('classes', fac); bpy.context.view_layer.objects.active = o; o.select_set(True); rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=4, cut_closed=True, vis_objects=[other], group_factors=fac, weld=0)
(P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); me = o.data; assert len(me.polygons) == len(f); c = np.array([me.vertices[k].co[:] for p in me.polygons for k in p.vertices]).reshape(-1, 3, 3); assert np.abs(c - g['v'][f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); np.savez(P / f'work/geo_{which}.npz', f=f, uv=uv.reshape(-1, 3, 2)); print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts')}, default=str)[:700])
