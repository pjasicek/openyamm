"""Step 3a (Blender): splits the figure into the sets Body and Head, the dagger is a set of its own; each is unwrapped with the shared UV tool (claude_shared/uv_atlas.py: PartUV charts, seam pass, sparrow packing).
uv.py <Body|Head|Dagger>. From work/frozen; writes work/uv_<set>.json and work/geo_<set>.npz (v, f, part, mat per face, inner = side never painted, corner normals n, uv; vertices are the rig's own; the dagger stands
upright here: its y is up). FROZEN once work/frozen/geo_<set>.npz exists: never run again (packing differs from run to run)."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'claude_shared'), str(P / 'scripts')]; import uv_atlas, sets
which = sys.argv[sys.argv.index('--') + 1]; assert not (P / f'work/frozen/geo_{which}.npz').exists(), 'frozen'
g = dict(np.load(P / 'work/frozen/rig.npz')); names = [str(x) for x in g['names']]; F, V, vp = g['f'], g['v'], g['part']; fm = np.array([str(x) for x in g['mats']])[g['mat']]; W = g['w']
if which == 'Dagger': d = np.load(P / 'work/frozen/dagger.npz'); V = d['v'][:, [0, 2, 1]] * [1, -1, 1]; F = d['f']; fm = np.array(['steel', 'grip', 'iron'])[d['m']]; vp = np.full(len(V), sets.NAMES.index('Dagger')); W = np.ones((len(V), 1)); names = ['Dagger']
fp = vp[F[:, 0]]; fam = np.array(sets.FAM)[fp]; pn = np.array(sets.NAMES)[fp]; mine = np.array([sets.belongs(i) for i in fp]) == which; fc = V[F].mean(1); fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]
inner = np.char.find(pn.astype(str), '_lid') >= 0          # lids inside boots, arms and hat; the hollow side of shoulder caps, collar and boot tops
from mathutils.bvhtree import BVHTree
for n in ('Cap.L', 'Cap.R', 'Collar', 'Boot.L_cuff', 'Boot.R_cuff'):      # a face is on the hollow side when its own cover stands close behind it and the open middle in front
    k = np.flatnonzero(pn == n)
    if not len(k) or which == 'Dagger': continue
    m = fc[k].mean(0); m = m - [0, 0, .05] if n.startswith('Cap') else m; to = m - fc[k]
    if not n.startswith('Cap'): to[:, 2] = 0
    inner[k] |= (fu[k] * to).sum(1) > .25 * np.linalg.norm(to, axis=1)
print('inner', {n: int((inner & (pn == n)).sum()) for n in np.unique(pn[inner])})
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    w = W[u]
    for j in np.flatnonzero(w.max(0) > .004):
        vg = o.vertex_groups.new(name=names[j])
        for x in np.flatnonzero(w[:, j] > .004): vg.add([int(x)], float(w[x, j]), 'REPLACE')
    def group(n, faces):
        if faces.any(): o.vertex_groups.new(name=n).add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    if name == 'Head': z = fc[k]; group('FACE', (fam[k] == 'Eye') | ((fam[k] == 'Skin') & (z[:, 2] > 1.625) & (z[:, 1] < -.045))); group('NECK', inner[k] | (fam[k] == 'Skin') & ((z[:, 2] < 1.585) | (z[:, 2] > 1.70)))
    if name == 'Body': lab = sets.labels(dict(v=V, f=f, part=fp[k])); group('LINE', inner[k] | np.isin(fm[k], ['sole']) & (fc[k][:, 2] < .015)); group('TRIM', (np.char.startswith(lab, 'Hand') | np.isin(fam[k], ('Pouch', 'Cuff', 'Bangle', 'Ring', 'Belt', 'Frontpipe', 'Stud'))) & ~inner[k])
    return o
o = make(which, mine); others = [] if which == 'Dagger' else [make('Other', ~mine)]; bpy.context.view_layer.objects.active = o; o.select_set(True); have = {v.name for v in o.vertex_groups}
kw = dict(Head=dict(head_groups=('FACE',), head_factor=1.7, group_factors=dict(NECK=.55)), Body=dict(head_groups=(), group_factors=dict(LINE=.40, TRIM=1.25)), Dagger={})[which]; assert all(x in have for x in kw.get('group_factors', {})), have
rep = uv_atlas.unwrap(o, size=sets.SIZE[which], margin_px=dict(Body=4, Head=3, Dagger=3)[which], cut_closed=True, vis_objects=others, **kw, **(dict(sparrow_fill=.40) if which == 'Dagger' else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; f = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices: weld-free
# corner normals: smooth inside a part; leather goods, soles and metal crisp over 62 degrees
_, pid = np.unique(np.c_[np.round(V * 2e4), vp[:, None]], axis=0, return_inverse=True); pid = pid.reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
soft = np.isin(fam, ('Skin', 'Eye', 'Arm', 'Vest', 'Trousers', 'Mask', 'Hat', 'Sack', 'Collar', 'Cap', 'Stud', 'Knot')); n = np.empty((len(f), 3, 3))
for r, i in enumerate(fid):
    for c in range(3): q = np.array(at[pid[f[r, c]]]); q = q[(fu[q] @ fu[i] > (-.2 if soft[i] else .47)) & ((fm[q] == fm[i]) | (which != 'Dagger'))]; s = fnn[q].sum(0); l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
np.savez(P / f'work/geo_{which}.npz', v=V, f=f, uv=uv[lp], n=n, part=fp[fid], mat=fm[fid], inner=inner[fid], fid=fid); print('GEO', which, len(f), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3))
