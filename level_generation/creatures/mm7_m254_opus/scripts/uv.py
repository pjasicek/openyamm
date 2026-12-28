"""UVs (Blender): uv.py <Body|Head> [quick]. Head = face, beard and the whole head dress, 1024; Body = the rest, 2048. Shared tool claude_shared/uv_atlas.py (PartUV charts, seam pass, sparrow packing).
From work/frozen; writes work/uv_<set>.json and work/geo_<set>.npz (v, f, part, mat, lin = inner side of a sheet per face, ri = rig vertex per corner, corner normals n, uv).
FROZEN once work/frozen/geo_<set>.npz exists: never run again (packing differs from run to run)."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; assert 'quick' in a or not (WD / f'frozen/geo_{which}.npz').exists(), 'frozen'
g = dict(np.load(WD / ('frozen/rig.npz' if (WD / 'frozen/rig.npz').exists() else 'rig.npz'))); parts = [str(x) for x in g['parts']]; skin = g['skin']; base = np.array([p.split('.')[0] for p in parts]); F = g['f']; V = g['v']; fp = skin[F[:, 0]]; fm = np.array([str(x) for x in g['mat']]); fb = base[fp]
c = V[F].mean(1); nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]
lin = np.zeros(len(F), bool); side = lambda k, o: k & ((nn * o).sum(1) < 0)
lin |= side(fb == 'Collar', c - [0, 0, 1.20]); lin |= side(fb == 'HeadCloth', (c - [0, -.03, 1.49]) * [1, 1, .25]); lin |= side(fb == 'ApronFront', np.array([[0, -1., 0]])); lin |= side(fb == 'ApronBack', np.array([[0, 1., 0]])); lin |= fm == 'lining'
head = np.isin(fb, ('Head', 'Beard', 'HeadCloth', 'Crown', 'Horn', 'Socket')); mine = head if which == 'Head' else ~head; print(which, int(mine.sum()), 'faces; linings', {str(b): int((lin & (fb == b)).sum()) for b in np.unique(fb[lin])})
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; ky, i = np.unique(f * 2 + lin[k][:, None], return_inverse=True); i = i.reshape(-1, 3); u = ky // 2; Vo = V[u].copy(); s_ = np.zeros_like(Vo); np.add.at(s_, i.reshape(-1), np.repeat(nn[k], 3, 0)); Vo -= (ky % 2)[:, None] * 1.6e-5 * s_ / np.maximum(np.linalg.norm(s_, axis=1), 1e-9)[:, None]      # inner and outer side of a sheet: own charts (the shift keeps the tool from welding them)
    me = bpy.data.meshes.new(name); me.from_pydata(Vo.tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(g['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    if name != which: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    b_, z, l = fb[k], c[k], lin[k]
    if which == 'Head': group('FACE', (b_ == 'Head') & (z[:, 1] < -.10) & (z[:, 2] > 1.42)); group('LINE', l); group('NECK', (b_ == 'Head') & (z[:, 2] < 1.40)); group('LID', (b_ == 'Crown') & (nn[k][:, 2] > .8) & (np.hypot(z[:, 0], z[:, 1] + .08) < .10))
    else: group('LINE', l); group('TRIM', np.isin(b_, ('Hand',))); group('SHEET', np.isin(b_, ('Collar', 'ApronFront', 'ApronBack')) & ~l)
    return o
o = make(which, mine); others = [make('Other', ~mine)]; bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.7, group_factors=dict(LINE=.36, NECK=.6, LID=.7)) if which == 'Head' else dict(head_groups=(), group_factors=dict(LINE=.36, TRIM=1.18, SHEET=.93))
rep = uv_atlas.unwrap(o, size=dict(Body=2048, Head=1024)[which], margin_px=4 if which == 'Body' else 3, cut_closed=True, vis_objects=others, **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (WD / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices: weld-free
np.savez(WD / f'geo_{which}.npz', v=V, f=ri, uv=uv[lp], n=g['n'][ri] / np.linalg.norm(g['n'][ri], axis=2)[..., None], part=fp[fid], mat=fm[fid], lin=lin[fid], ri=ri, fid=fid); u_ = uv[lp]; A3 = np.linalg.norm(np.cross(V[ri][:, 1] - V[ri][:, 0], V[ri][:, 2] - V[ri][:, 0]), axis=1); A2 = np.abs(np.cross(u_[:, 1] - u_[:, 0], u_[:, 2] - u_[:, 0])); S_ = dict(Body=2048, Head=1024)[which]; ppm = np.sqrt(A2 / np.maximum(A3, 1e-12)) * S_
for b in np.unique(fb[fid]): k = (fb[fid] == b) & ~lin[fid]; print('  %-12s area %.3f m2, %5.0f px/m' % (b, A3[k].sum() / 2, np.average(ppm[k], weights=A3[k]))) if k.any() else None
