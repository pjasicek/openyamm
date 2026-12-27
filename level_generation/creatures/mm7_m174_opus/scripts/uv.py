"""Step 3a (Blender): the figure in two sets, Head (mask, rim, rays, cap, straps, eyes, neck) and Body (all else), each unwrapped with claude_shared/uv_atlas.py. uv.py <Body|Head> [quick] [try].
Reads work/frozen; writes work/uv_<set>.json and work/geo_<set>.npz (v, f, part, mat, lin = lining per face, ri = rig vertex per corner, n corner normals, uv). FROZEN once work/frozen/geo_<set>.npz exists:
packing differs from run to run, never run it again then. 'try' reads the open work/rig.npz and writes work/tmp/geo_<set>.npz: only to see how the charts come out."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; TRY = 'try' in a; OUT = P / ('work/tmp' if TRY else 'work'); assert TRY or not (P / f'work/frozen/geo_{which}.npz').exists(), 'frozen'
g = dict(np.load(P / ('work/rig.npz' if TRY else 'work/frozen/rig.npz'))); parts = [str(x) for x in g['parts']]; base = np.array([p.split('.')[0] for p in parts]); base = np.array(['Ray' if b.startswith('Ray') else b for b in base]); F, V = g['f'], g['v']; fp = g['part'][F[:, 0]]; fm = np.array([str(x) for x in g['mats']])[g['mat']]
fc = V[F].mean(1); fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); lin = np.isin(fm, ('lining', 'dressin')) | (fm == 'dark') & (base[fp] == 'SkirtIn'); mine = np.isin(base[fp], ('Mask', 'Rim', 'Ray', 'Cap', 'Strap', 'Eye', 'Skin')) == (which == 'Head')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    if name != which: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    b_, l = base[fp[k]], lin[k]
    if which == 'Head': group('FACE', np.isin(b_, ('Mask', 'Eye'))); group('LESS', np.isin(b_, ('Skin', 'Cap')))
    else: group('LINE', l | np.isin(b_, ('Shoe', 'SkirtIn'))); group('TRIM', np.isin(b_, ('Cuff', 'Cord', 'Collar', 'Front', 'Band')) & ~l); group('HAND', (b_ == 'Arm') & (np.abs(fc[k][:, 0]) > .30))
    return o
o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.7, group_factors=dict(LESS=.6)) if which == 'Head' else dict(group_factors=dict(LINE=.36, TRIM=1.2, HAND=1.5))
rep = uv_atlas.unwrap(o, size=1024 if which == 'Head' else 2048, margin_px=3 if which == 'Head' else 4, cut_closed=True, vis_objects=[other], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (OUT / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices
ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]; pid = np.unique(np.c_[np.round(V * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
hard = np.isin(base, ('Rim', 'Eye', 'Cuff', 'Collar')); n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    for c in range(3): q = np.array(at[pid[ri[r, c]]]); q = q[(fu[q] @ fu[i] > (.47 if hard[fp[i]] else -.2)) & (lin[q] == lin[i])]; s = fnn[q].sum(0); l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
np.savez(OUT / f'geo_{which}.npz', v=V, f=ri, uv=uv[lp], n=n, part=fp[fid], mat=fm[fid], lin=lin[fid], ri=ri, fid=fid); print('GEO', which, len(ri), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'lining', int(lin[fid].sum()))
