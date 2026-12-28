"""Paint, step 2 (Blender): uv.py <Body|Head|Bow> [quick]: UVs of one set with the shared tool (claude_shared/uv_atlas.py: PartUV charts, seam pass, sparrow packing) -> work/geo_<set>.npz
(v, f, uv, n, part, mat, lin, fid). The accepted one lies in work/frozen/geo_<set>.npz and is never made again: the packing differs from run to run."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'claude_shared')]; import uv_atlas, sets
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; assert 'quick' in a or not (WD / f'frozen/geo_{which}.npz').exists(), 'frozen'
g = sets.rig(); V, F = g['v'].astype(float), g['f']; pn = np.array(sets.names())[g['part']]; grp = np.array([sets.group(x) for x in pn]); st = lambda *x: np.array([n.startswith(x) for n in pn]); fc = V[F].mean(1); lin = st('Lining', 'Dark'); mine = grp == which; JN = [str(x) for x in g['names']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', g['part'][k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=JN[j])
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    def group(n, m):
        m = m[k]
        if m.any(): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[m])], 1., 'REPLACE')
    if name == 'Head': group('LINE', lin); group('FACE', (st('Skull', 'Teeth', 'Jaw') & (fc[:, 1] < -.03)))
    if name == 'Body': group('LINE', lin); group('LOW', st('Bone.ribs', 'Bone.breast', 'Bone.spine', 'Bone.neck', 'Bone.blade')); group('TRIM', st('Bone.finger', 'Bone.meta', 'Bone.wrist', 'Glove.hand', 'Glove.finger', 'Buckle', 'Button'))
    if name == 'Bow': group('LOW', st('Bow.String')); group('MID', st('Bow.Spare'))
    return o
o = make(which, mine); others = [make('Other', ~mine & (grp != 'Bow'))] if which != 'Bow' else []; bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(Head=dict(head_groups=('FACE',), head_factor=1.65, group_factors=dict(LINE=.25)), Body=dict(head_groups=(), group_factors=dict(LINE=.22, LOW=.65, TRIM=1.15)), Bow=dict(head_groups=(), group_factors=dict(LOW=.55, MID=.80)))[which]
rep = uv_atlas.unwrap(o, size=sets.SIZE[which], margin_px=3, cut_closed=True, vis_objects=others, **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else dict(sparrow_seconds=150, sparrow_fill=.70)))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (WD / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons])
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1); n = np.take_along_axis(g['n'][fid], od[:, :, None], 1)      # corners in the frozen file's own order of this mesh
np.savez(WD / f'geo_{which}.npz', v=V, f=ri, uv=uv[lp], n=n, part=g['part'][fid], mat=g['mat'][fid], lin=lin[fid], fid=fid); print('GEO', which, int(mine.sum()), '->', len(ri), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3))
