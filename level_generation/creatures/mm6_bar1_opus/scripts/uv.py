"""UVs: uv.py <Head|Body> [quick]: one texture set of work/rig.npz, unwrapped with claude_shared/uv_atlas.py (PartUV charts, seam pass, sparrow packing).
Writes uv_<set>.blend, uv_<set>.json and geo_<set>.npz (v, f, uv, n per corner, part, lin = lining per face, ri = rig vertex per corner) into the folder of uvsets.py.
Never run again in work/frozen once the paint views are rendered: the packing differs from run to run."""
import bpy, sys, json
from pathlib import Path
import numpy as np
S = Path(__file__).resolve().parent; sys.path[:0] = [str(S), str(S.parents[1] / 'claude_shared')]; import uv_atlas; from uvsets import *
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; D.mkdir(parents=True, exist_ok=True); assert D.name != 'frozen' or not (D / f'geo_{which}.npz').exists(), 'frozen'
g = np.load((D if D.name == 'frozen' else P / 'work') / 'rig.npz'); parts = [str(x) for x in g['parts']]; F, V = g['f'], g['v']; fp = g['part'][F[:, 0]]; fa = np.array([fam(n) for n in parts]); mt = np.array([material(n) for n in parts]); LIN = np.array([islining(n) for n in parts]); lin = LIN[fp]; mine = np.isin(fa[fp], HEAD) == (which == 'Head')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; fc = V[F].mean(1); EZ = V[np.isin(g['part'], np.flatnonzero(fa == 'Eye'))].mean(0)[2]; WR = {s: g['pos'][[str(x) for x in g['names']].index(f'B_{s}_Hand')] for s in 'LR'}
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    if name != which: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    b, z, l = fa[fp[k]], fc[k], lin[k]
    if which == 'Head': face = (b == 'Eye') | (b == 'Head') & (z[:, 1] < -.055) & (z[:, 2] > EZ - .125); group('FACE', face); group('BACK', (b == 'Head') & ~face); group('LINE', l)
    else: group('LINE', l | (mt[fp[k]] == 'red')); group('HAND', (b == 'Glove') & (z[:, 2] < np.where(z[:, 0] > 0, WR['L'][2], WR['R'][2]) + .02)); group('DEAR', np.isin(b, ('Cuirass', 'Pad', 'Belt', 'Buckle', 'Stud')) & ~l)
    return o
o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True); body = which == 'Body'
kw = dict(head_groups=(), group_factors=dict(LINE=.35, HAND=1.25, DEAR=1.25)) if body else dict(head_groups=('FACE',), head_factor=2.4, group_factors=dict(BACK=.8, LINE=.3))
rep = uv_atlas.unwrap(o, size=2048 if body else 1024, margin_px=4 if body else 3, cut_closed=True, vis_objects=[other], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (D / f'uv_{which}.json').write_text(json.dumps(rep, default=str)); bpy.data.objects.remove(other); bpy.ops.wm.save_as_mainfile(filepath=str(D / f'uv_{which}.blend'))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); assert len(f) == mine.sum(), (len(f), int(mine.sum()))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices
# corner normals: smooth inside a part, borders of cloth and lining apart, gold pieces crisp over 60 degrees
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fn, axis=1); fu = fn / np.maximum(ar, 1e-14)[:, None]; pid = np.unique(np.c_[np.round(V * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
hard = np.isin(mt, ('gold', 'stone', 'turquoise', 'steel')); n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    for c in range(3): q = np.array(at[pid[ri[r, c]]]); q = q[fu[q] @ fu[i] > (.5 if hard[fp[i]] else -.2)]; s = fn[q].sum(0) if len(q) else fn[i]; l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
np.savez(D / f'geo_{which}.npz', v=V, f=ri, uv=uv[lp], n=n, part=fp[fid], lin=lin[fid], ri=ri, fid=fid); print('GEO', which, len(ri), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'lining', int(lin[fid].sum()))
