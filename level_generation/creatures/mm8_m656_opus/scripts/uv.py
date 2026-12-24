"""Step 3a (Blender): splits the figure into the sets Body and Head, sword and scabbard are sets of their own; each is unwrapped with the shared UV tool (claude_shared/uv_atlas.py: PartUV charts, seam pass,
sparrow packing). uv.py <Body|Head|Sword|Scabbard> [quick]. From work/frozen; writes work/uv_<set>.json and work/geo_<set>.npz (v, f, part, mat, lin = lining per face, ri = rig vertex per corner,
corner normals n, uv). FROZEN once work/frozen/geo_<set>.npz exists: never run again (packing differs from run to run)."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; assert 'quick' in a or not (P / f'work/frozen/geo_{which}.npz').exists(), 'frozen'
g = dict(np.load(P / 'work/frozen/rig.npz')); prop = which in ('Sword', 'Scabbard')
if prop:
    d = np.load(P / f'work/frozen/props/{which}.npz'); T, M = [], []
    for q, m in zip(d['lf'], d['lm']): t = [q[:3]] if q[3] < 0 else [q[[0, 1, 2]], q[[0, 2, 3]]]; T += t; M += [str(m)] * len(t)
    g.update(v=d['lv'], f=np.array(T), mat=np.array(M), part=np.zeros(len(d['lv']), int), parts=np.array([which]), w=np.ones((len(d['lv']), 1)), names=np.array(['Root']))
parts = [str(x) for x in g['parts']]; base = np.array([p.split('.')[0] for p in parts]); F = g['f']; fp = g['part'][F[:, 0]]; fm = np.array([str(x) for x in g['mat']]); V = g['v']; fc = V[F].mean(1); fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
lin = (fm == 'dark') & (which != 'Scabbard')
HEAD = ('Skin', 'Eye', 'Hair', 'Locks', 'Moustache'); hd = np.isin(base[fp], HEAD); mine = np.ones(len(F), bool) if prop else hd if which == 'Head' else ~hd
inner = np.zeros(len(F), bool)                             # the hollow side of the shoulder plates, for the paint only
for s in 'LR':
    if prop: break
    k = fp == parts.index('Pauldron.' + s); j = g['pos'][[str(x) for x in g['names']].index(f'B_{s}_Pauldron')]; inner |= k & ((fnn * (fc - j - [0, 0, -.05])).sum(1) < 0)
print('inner', int(inner.sum()), 'lining', int(lin.sum()))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(g['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    if name != which or prop: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    b_, z, l, m = base[fp[k]], fc[k], lin[k], fm[k]
    if which == 'Head': group('FACE', (b_ == 'Eye') | (b_ == 'Moustache') | ((b_ == 'Skin') & (z[:, 2] > 1.425) & (z[:, 1] < -.045))); group('NECK', (b_ == 'Skin') & (z[:, 2] < 1.405))
    else: group('LINE', l | (m == 'sole') & (z[:, 2] < .02)); group('TRIM', np.isin(b_, ('Hand', 'Belt', 'Buckle', 'Helmet', 'Nasal', 'Crest', 'Collar', 'Forearm', 'Horn', 'Socket')) & ~l)
    return o
o = make(which, mine); others = [] if prop else [make('Other', ~mine)]; bpy.context.view_layer.objects.active = o; o.select_set(True)
SIZE = dict(Body=2048, Head=1024, Sword=1024, Scabbard=512)[which]
kw = dict(head_groups=('FACE',), head_factor=1.8, group_factors=dict(NECK=.55)) if which == 'Head' else dict(head_groups=(), group_factors=dict(LINE=.38, TRIM=1.25)) if which == 'Body' else {}
rep = uv_atlas.unwrap(o, size=SIZE, margin_px=4 if which == 'Body' else 3, cut_closed=True, vis_objects=others, **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else dict(sparrow_fill=.40) if prop else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1); f = ri; v = V      # corners in the rig's own vertices: weld-free
# corner normals: smooth inside a part; plates, belts and soles crisp over 58 degrees, everything over 100 degrees; larger faces count more
ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]; pid = np.unique(np.c_[np.round(V * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
hard = np.isin(base, ('Collar', 'Pauldron', 'Helmet', 'Socket', 'Buckle', 'Sole', 'Belt', 'UpperArm', 'Elbow', 'Forearm', 'Nasal', 'Crest', 'Cuff', 'Strap', 'Tabs', 'Sword', 'Scabbard')); n = np.empty((len(f), 3, 3))
for r, i in enumerate(fid):
    for c in range(3): q = np.array(at[pid[f[r, c]]]); q = q[(fu[q] @ fu[i] > (.53 if hard[fp[i]] else -.17)) & ((fm[q] == fm[i]) | (base[fp[i]] != 'Skin'))]; s = fnn[q].sum(0); l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
np.savez(P / f'work/geo_{which}.npz', v=v, f=f, uv=uv[lp], n=n, part=fp[fid], mat=fm[fid], lin=lin[fid], inner=inner[fid], ri=ri, fid=fid); print('GEO', which, len(f), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3), 'lining', int(lin[fid].sum()))
