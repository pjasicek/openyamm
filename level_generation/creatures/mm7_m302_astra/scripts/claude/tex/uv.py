"""uv.py <Body|Head|Club> [quick] (Blender): one atlas per set with the shared UV tool (PartUV charts, seam pass, sparrow packing). From work/tex/frozen; writes work/tex/geo_<set>.npz (v, f, part, mat, lin, ri, corner normals n, uv, fid).
Never run again once frozen/geo_<set>.npz exists (packing differs from run to run)."""
import bpy, sys, json, os
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[3]; WD = P / os.environ.get('WORKDIR', 'work/tex'); sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; assert 'quick' in a or not (WD / f'frozen/geo_{which}.npz').exists(), 'frozen'
g = dict(np.load(WD / 'frozen/rig.npz')); prop = which == 'Club'; parts = [str(x) for x in g['parts']]
if prop:
    d = np.load(WD / 'frozen/parts/Club.npz'); g.update(v=d['lv'], f=d['lf'][:, :3], mat=d['lm'], part=np.full(len(d['lv']), parts.index('Club')), w=np.ones((len(d['lv']), 1)), names=np.array(['Root']), seen=np.ones(len(d['lf'])))
base = np.array([p.split('.')[0] for p in parts]); F = g['f']; fp = g['part'][F[:, 0]]; fm = np.array([str(x) for x in g['mat']]); V = g['v']; fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); lin = g['seen'] == 0
wid = np.unique(np.c_[np.round(V * 1e6), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1)      # welded per part; the seams between seen and never-seen faces are cut
def spread(a, b, n):
    c = np.arange(n)
    while True:
        m = np.minimum(c[a], c[b]); d = c.copy(); np.minimum.at(d, a, m); np.minimum.at(d, b, m)
        if (d == c).all(): return c
        c = d
fw = np.sort(np.concatenate([wid[F][:, [0, 1]], wid[F][:, [1, 2]], wid[F][:, [2, 0]]]), 1); ei = np.tile(np.arange(len(F)), 3); eu, en = np.unique(fw, axis=0, return_inverse=True); en = en.reshape(-1)
for want in (False,):                                     # scraps: a hidden island under 12 faces goes with what lies round it
    k_ = lin == (not want); o_ = np.argsort(en, kind='stable'); e2, f2 = en[o_], ei[o_]; p_ = (e2[1:] == e2[:-1]) & k_[f2[1:]] & k_[f2[:-1]]; c_ = spread(f2[1:][p_], f2[:-1][p_], len(F)); sz = np.bincount(c_, minlength=c_.max() + 1)[c_]
    if not want: lin = lin & ~(k_ & (sz < 12))
lin |= fm == 'dark'; print('lining faces', int(lin.sum()))
HEAD = ('Skin', 'Eye', 'Beard', 'Locks', 'Tache', 'Nape', 'Brow'); hd = np.isin(base[fp], HEAD); mine = np.ones(len(F), bool) if prop else hd if which == 'Head' else ~hd
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; key = wid[f] * 2 + lin[k][:, None]; _, first, i = np.unique(key, return_index=True, return_inverse=True); u = f.ravel()[first]; i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(g['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    if name != which or prop: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    group('LINE', lin[k])
    if which == 'Head': z = V[F].mean(1)[k]; b_ = base[fp[k]]; group('FACE', (b_ == 'Eye') | ((b_ == 'Skin') & (z[:, 1] < -.07) & (z[:, 2] > 1.05) & ~lin[k])); group('BROW', (b_ == 'Brow'))
    else: group('TRIM', np.isin(base[fp[k]], ('Buckle', 'Stud', 'Rivets', 'Hand', 'Laces')) & ~lin[k])
    return o
o = make(which, mine); others = [] if prop else [make('Other', ~mine)]; bpy.context.view_layer.objects.active = o; o.select_set(True)
SIZE = dict(Body=2048, Head=1024, Club=1024)[which]
kw = dict(head_groups=('FACE', 'BROW'), head_factor=1.6, group_factors=dict(LINE=.26)) if which == 'Head' else dict(head_groups=(), group_factors=dict(LINE=.26, TRIM=1.25)) if which == 'Body' else {}
rep = uv_atlas.unwrap(o, size=SIZE, margin_px=4 if which == 'Body' else 3, cut_closed=True, vis_objects=others, weld=0, **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else dict(sparrow_fill=.40) if prop else dict(sparrow_runs=8)))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (WD / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1); f = ri; v = V      # corners in the rig's own vertices: weld-free
# corner normals: smooth inside a part; leather rims, buckle, studs and soles crisp over 58 degrees, everything over 100 degrees; larger faces count more
ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]; pid = np.unique(np.c_[np.round(V * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
hard = np.isin(base, ('Bracer', 'Buckle', 'Belt', 'Sole')); n = np.empty((len(f), 3, 3))
for r, i in enumerate(fid):
    for c in range(3): q = np.array(at[pid[f[r, c]]]); q = q[fu[q] @ fu[i] > (.53 if hard[fp[i]] else -.17)]; s = fnn[q].sum(0); l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
np.savez(WD / f'geo_{which}.npz', v=v, f=f, uv=uv[lp], n=n, part=fp[fid], mat=fm[fid], lin=lin[fid], inner=np.zeros(len(fid), bool), ri=ri, fid=fid); print('GEO', which, len(f), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3), 'lining', int(lin[fid].sum()))
