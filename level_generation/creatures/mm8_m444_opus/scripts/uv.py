"""Step 3a: splits head and body sets and unwraps each with the shared UV tool (claude_shared/uv_atlas.py: PartUV charts, seam pass, sparrow packing). uv.py <Head|Body> [quick].
Built from work/frozen/rig.npz. Writes work/uv_<set>.blend, uv_<set>.json and work/geo_<set>.npz (v, f, part, mat, lin = lining per face, ri = rig vertex per corner, corner normals n
and uvs). FROZEN since the paint views were rendered: never run again (packing differs from run to run)."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; assert 'quick' in a or not (P / f'work/frozen/geo_{which}.npz').exists(), 'frozen'
g = np.load(P / 'work/frozen/rig.npz'); parts = [str(x) for x in g['parts']]; base = np.array([p.split('.')[0].split('_')[0] if p.startswith('Cap') else p.split('.')[0] for p in parts]); F = g['f']; fp = g['part'][F[:, 0]]; fm = g['mat']; V = g['v']
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/frozen/low.blend')); lin = np.zeros(len(F), bool)
for n, i in [(n, i) for i, n in enumerate(parts)]:       # linings lie behind lin_start in their part
    o = bpy.data.objects.get(n)
    if o and 'lin_start' in o: s = np.flatnonzero(g['part'] == i); lin |= (fp == i) & (F.min(1) >= s[0] + o['lin_start'])
HEAD = ('Skin', 'Eye', 'Beard', 'Lock', 'Moustache'); hd = np.isin(base[fp], HEAD); mine = (hd if which == 'Head' else ~hd) & (base[fp] != 'Sword')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
fc = V[F].mean(1); neck = (base[fp] == 'Skin') & (fc[:, 2] < 1.555) & (fc[:, 1] < -.03) | (base[fp] == 'Skin') & (fc[:, 2] < 1.50)
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(g['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    if name != which: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    b_, z, l, m = base[fp[k]], fc[k], lin[k], np.array([str(x) for x in g['mats']])[fm[k]]
    if which == 'Head': group('FACE', (b_ == 'Eye') | ((b_ == 'Skin') & (z[:, 2] > 1.578) & (z[:, 1] < -.055))); group('NECK', neck[k])
    else: group('LINE', l | (m == 'sole')); group('TRIM', np.isin(b_, ('Hand', 'Belt', 'Buckle', 'Tongue', 'Bandolier', 'Drop', 'Collar', 'Pocket', 'PocketFlap')) & ~l)
    return o
o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.7, group_factors=dict(NECK=.45)) if which == 'Head' else dict(head_groups=(), group_factors=dict(LINE=.45, TRIM=1.3))
rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=4 if which == 'Body' else 3, cut_closed=True, vis_objects=[other], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); bpy.data.objects.remove(other); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend'))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1); f_ = f; f = ri; v = V      # corners in the rig's own vertices: weld-free
# corner normals as in the accepted untextured GLB: smooth in a part and material, cloth and leather crisp over 62 degrees; the lips' closing line is crisp
K = base[fp] != 'Sword'; idx = np.flatnonzero(K); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fn, axis=1); fu = fn / np.maximum(ar, 1e-14)[:, None]; pid = np.unique(np.c_[np.round(V * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in idx: [at[pid[x]].append(i) for x in F[i]]
hard = np.array([p.startswith(('Belt', 'Cuff', 'Pocket', 'Collar', 'Boot', 'BoxPouch', 'HipPouch', 'Case', 'Sheath', 'Buckle')) for p in parts]); n = np.empty((len(f), 3, 3))
for r, i in enumerate(fid):
    for c in range(3): q = np.array(at[pid[f[r, c]]]); q = q[(fu[q] @ fu[i] > (.47 if hard[fp[i]] else -.2)) & ((fm[q] == fm[i]) | (base[fp[i]] != 'Skin'))]; s = fn[q].sum(0); l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
np.savez(P / f'work/geo_{which}.npz', v=v, f=f, uv=uv[lp], n=n, part=fp[fid], mat=fm[fid], lin=lin[fid], ri=ri, fid=fid); print('GEO', which, len(f), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3), 'lining', int(lin[fid].sum()))
