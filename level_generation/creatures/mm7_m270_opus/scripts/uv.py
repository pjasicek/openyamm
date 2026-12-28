"""Step 3a (Blender): uv.py <Body|Head|Staff> [quick]: unwraps one set of the frozen mesh (work/frozen) with the shared UV tool (claude_shared/uv_atlas.py: PartUV charts, seam pass, sparrow
packing). Writes work/geo_<set>.npz (v, f = ri rig vertex per corner, corner normals n, uv, part per face, lin = lining per face) and uv_<set>.json. Final once work/frozen/geo_<set>.npz exists."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; assert 'quick' in a or not (WD / f'frozen/geo_{which}.npz').exists(), 'frozen'
g = dict(np.load(WD / 'frozen/rig.npz')); prop = which == 'Staff'
if prop:
    z = np.load(WD / 'frozen/low.npz'); T, F_, pt, PN, o = [], [], [], [], 0
    for n in map(str, z['names']):
        if n.startswith('Staff'): v = z[n + '_v']; f = z[n + '_f'][:, :3].astype(int); f = f[np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-11]; T.append(v); F_.append(f + o); pt.append(np.full(len(v), len(PN))); PN.append(n); o += len(v)
    g.update(v=np.concatenate(T), f=np.concatenate(F_), part=np.concatenate(pt), parts=np.array(PN), w=np.ones((o, 1)), names=np.array(['Root']))
parts = [str(x) for x in g['parts']]; base = np.array([p.split('.')[0] for p in parts]); F = g['f']; fp = g['part'][F[:, 0]]; V = g['v']
LIN = ('Niche', 'CoifIn', 'BeltIn', 'WingIn', 'SleeveIn', 'CuffIn', 'SkirtIn', 'Core', 'Plug', 'Throat', 'NeckPad', 'Leg', 'Strap'); lp_ = np.array([b in LIN or p.startswith('Crown.in') for b, p in zip(base, parts)]); lin = lp_[fp]
mine = np.ones(len(F), bool) if prop else (g['mat'] == 1) == (which == 'Head')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(g['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    if name != which: return o
    vb = base[g['part'][u]]; vp = np.array(parts)[g['part'][u]]; v = V[u]
    def group(n, m): o.vertex_groups.new(name=n).add([int(x) for x in np.flatnonzero(m)], 1., 'REPLACE')
    if which == 'Head': group('FACE', np.isin(vb, ('Teeth', 'Jaw', 'Cheek')) | ((vb == 'Skull') & (v[:, 1] < -.02))); group('LINE', lp_[g['part'][u]])
    elif which == 'Body': group('LINE', lp_[g['part'][u]]); group('TRIM', np.isin(vb, ('Hand', 'Trim', 'Knot', 'Belt', 'Neck')) | (vp == 'Plate.front')); group('LOW', np.isin(vb, ('Shoe', 'Blade')))          # under the skirt, inside the shoulder
    else: group('TRIM', np.char.startswith(vp, 'Staff.crystal') | np.char.startswith(vp, 'Staff.horn'))
    return o
o = make(which, mine); others = [] if prop else [make('Other', ~mine)]; bpy.context.view_layer.objects.active = o; o.select_set(True); SIZE = dict(Body=2048, Head=1024, Staff=1024)[which]
kw = dict(Head=dict(head_groups=('FACE',), head_factor=1.5, group_factors=dict(LINE=.45)), Body=dict(head_groups=(), group_factors=dict(LINE=.36, TRIM=1.08, LOW=.72)), Staff=dict(head_groups=(), group_factors=dict(TRIM=1.3)))[which]
rep = uv_atlas.unwrap(o, size=SIZE, margin_px=4 if which == 'Body' else 3, cut_closed=True, vis_objects=others, **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (WD / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices
# corner normals: smooth inside a part up to a limit; bones, trims, coif round, plates and edges crisper; the gem keeps its facets
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fn, axis=1); fu = fn / np.maximum(ar, 1e-15)[:, None]; pid = np.unique(np.c_[np.round(V * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
SM = np.array([.999 if p.startswith('Staff.crystal') else .12 if p.startswith(('Hand', 'Bone', 'Blade', 'Sinew', 'Skull', 'Cheek', 'Jaw', 'Shoe', 'Neck', 'Trim', 'Pearl', 'Coif', 'Sleeve', 'Skirt', 'Dome')) else .5 for p in parts]); n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    for c in range(3): q = np.array(at[pid[ri[r, c]]]); q = q[fu[q] @ fu[i] > SM[fp[i]] - 1e-6]; s = fn[q].sum(0) if len(q) else fn[i]; l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-15 else [0, 0, 1]
np.savez(WD / f'geo_{which}.npz', v=V, f=ri, ri=ri, uv=uv[lp], n=n, part=fp[fid], lin=lin[fid], fid=fid, parts=np.array(parts)); print('GEO', which, len(ri), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3), 'lining', int(lin[fid].sum()))
