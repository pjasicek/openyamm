"""Splits head and body sets and unwraps each with the shared UV tool (claude_shared/uv_atlas.py). uv.py <Head|Body> [quick]. Built from work/frozen/rig.npz, so vertices and
weights are the rig's own. Writes work/uv_<set>.json and work/geo_<set>.npz (v, f, part per face, ri = rig vertex per corner, corner normals and uvs). FROZEN once painted."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; g = np.load(P / 'work/frozen/rig.npz'); parts = [str(x) for x in g['parts']]; base = np.array([p.split('.')[0] for p in parts]); fp = g['part'][g['f'][:, 0]]
HEAD = ('Skin', 'Eyes', 'Mouth', 'Hair', 'Bun', 'Ringlets', 'Pearls', 'Gold'); hd = np.isin(base[fp], HEAD); T = g['v'][g['f']]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; mid = T.mean(1)
rad = mid * [1, 1, 0]; rad /= np.maximum(np.linalg.norm(rad, axis=1), 1e-9)[:, None]; inner = np.isin(base[fp], ('Skirt',)) & ((fn * rad).sum(1) < -.15) & (mid[:, 2] < .86); print('lining faces', inner.sum())
only_in = np.ones(len(g['v']), bool); only_in[g['f'][~inner].ravel()] = 0
FAC = dict(LINE=(('Leg',), .5), TRIM=(('Hand', 'Scissors', 'Lace'), 1.35), FINE=(('Cuff', 'Frill', 'Apron', 'Pocket'), 1.12)) if which == 'Body' else dict(CURL=(('Ringlets', 'Pearls', 'Gold'), .9), DARK=(('Mouth',), .5))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = g['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(g['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    vb = base[g['part'][u]]
    for n, (ps, _) in FAC.items(): o.vertex_groups.new(name=n).add([int(x) for x in np.flatnonzero(np.isin(vb, ps) | (only_in[u] if n == 'LINE' else False))], 1., 'REPLACE')
    if which == 'Head' and name == which: v = g['v'][u]; o.vertex_groups.new(name='FACE').add([int(x) for x in np.flatnonzero((vb == 'Eyes') | ((vb == 'Skin') & (v[:, 2] > 1.29) & (v[:, 1] < -.075)))], 1., 'REPLACE')
    return o
mine = hd if which == 'Head' else ~hd; o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(group_factors={n: f for n, (_, f) in FAC.items()}, head_groups=('FACE',) if which == 'Head' else ()); kw.update(dict(head_factor=1.6) if which == 'Head' else {})
rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=4 if which == 'Body' else 2, cut_closed=True, vis_objects=[other], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons])
ri = g['f'][fid]; d = np.linalg.norm(g['v'][ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # the corner of the rig face under each corner here
n = g['n'][ri]; ln = np.linalg.norm(n, axis=2, keepdims=True); n = np.where(ln > 1e-9, n / np.maximum(ln, 1e-12), fn[fid][:, None])      # the sculpture's own normals, as rigged
np.savez(P / f'work/geo_{which}.npz', v=v, f=f, uv=uv[lp], n=n, part=fp[fid], ri=ri, fid=fid); print('GEO', which, len(f), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3))
