"""Step 3a: splits head and body sets and unwraps each with the shared UV tool (claude_shared/uv_atlas.py: PartUV charts, seam pass, sparrow
packing). uv.py <Head|Body> [quick]. Built from work/rig.npz, so vertices and weights are the rig's own. Writes work/uv_<set>.blend, uv_<set>.json and
work/geo_<set>.npz (v, f, part per face, ri = rig vertex per corner, corner normals and uvs). FROZEN once painted."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']]; base = np.array([p.split('.')[0] for p in parts]); fp = g['part'][g['f'][:, 0]]
hd = g['mat'] == 1; FULL = np.array(parts)[fp]
LOW_ = tuple(sorted({p for p in parts if p.startswith(('Plug', 'Inner', 'Niche', 'Rib', 'Lip')) or '.inner' in p or p in ('Cloth.front2', 'Cloth.back2')})); FAC = dict(LINE=(LOW_, .60), FINE=(('Hand', 'Cuirass', 'Buckle', 'Disc', 'Gem', 'Red'), 1.25)) if which == 'Body' else {}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = g['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(g['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    vb = base[g['part'][u]]; vf = np.array(parts)[g['part'][u]]
    for n, (ps, _) in FAC.items(): o.vertex_groups.new(name=n).add([int(x) for x in np.flatnonzero(np.isin(vb, ps) | np.isin(vf, ps))], 1., 'REPLACE')
    if which == 'Head' and name == which: v = g['v'][u]; o.vertex_groups.new(name='FACE').add([int(x) for x in np.flatnonzero(np.isin(vb, ('Eye', 'Teeth')) | (np.isin(vb, ('Skull', 'Jaw')) & (v[:, 1] < -.02)))], 1., 'REPLACE')
    return o
mine = hd if which == 'Head' else ~hd; o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.45) if which == 'Head' else dict(head_groups=(), group_factors={n: f for n, (_, f) in FAC.items()})
rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=4 if which == 'Body' else 2, cut_closed=True, vis_objects=[other], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); bpy.data.objects.remove(other); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend'))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons])
ri = g['f'][fid]; d = np.linalg.norm(g['v'][ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # the corner of the rig face that sits under each corner here
# normals: smooth within 60 degrees at every corner, as the clay export did
V, F = g['v'], g['f']; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); un = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-15); at_ = [[] for _ in V]
for i, t_ in enumerate(F):
    for x in t_: at_[x].append(i)
n = np.zeros((len(ri), 3, 3))
for i, (t_, fi) in enumerate(zip(ri, fid)):
    for k, x in enumerate(t_): q = [j for j in at_[x] if un[j] @ un[fi] > .5] or [fi]; m = fn[q].sum(0); n[i, k] = m / (np.linalg.norm(m) + 1e-15)
np.savez(P / f'work/geo_{which}.npz', v=v, f=f, uv=uv[lp], n=n, part=fp[fid], ri=ri, fid=fid); print('GEO', which, len(f), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3))
