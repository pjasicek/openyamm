"""UVs (Blender): the texture sets made here (a fourth one, Trim, is made of plain strips by uv_trim.py), Head (skin above the necklace, eye, hair, beard, brow; 1K), Body (all else; 2K), Rock (the boulder; 1K), each unwrapped with claude_shared/uv_atlas.py. uv.py <Body|Head|Rock> [quick] [try].
Reads work/frozen; writes work/frozen/geo_<set>.npz (v, f = rig vertex per corner, fid = rig triangle, lab = name per triangle, n corner normals, uv, inn = linings). FROZEN once that file exists: packing differs from run to run. 'try' reads work/ and writes work/tmp/geo_<set>.npz."""
import bpy, json, os, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'claude_shared'), str(P / 'scripts')]; import uv_atlas, sets
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; TRY = 'try' in a; SRC = P / ('work' if TRY else 'work/frozen'); OUT = P / ('work/tmp' if TRY else 'work/frozen'); assert TRY or not (OUT / f'geo_{which}.npz').exists(), 'frozen'
un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
if which == 'Rock':
    z = np.load(SRC / 'boulder.npz'); V = z['Boulder|v'].astype(float); F = z['Boulder|f'][:, :3].astype(int); part = np.zeros(len(V), int); lab = np.full(len(F), 'Boulder', 'U24'); c = V[F].mean(1); base = lab.copy(); mine = np.ones(len(F), bool)
else:
    g = dict(np.load(SRC / 'rig.npz', allow_pickle=True)); parts = [str(x) for x in g['parts']]; names = [str(x) for x in g['names']]; F, V, W, part = g['f'], g['v'].astype(float), g['w'], g['part']; lab = np.array(parts)[part[F[:, 0]]].astype('U24'); c = V[F].mean(1); sh = lambda *k: W[:, [i for i, n in enumerate(names) if any(x in n for x in k)]].sum(1)[F].mean(1)
    s_ = np.where(c[:, 0] > 0, '.L', '.R'); put = lambda k, n, sd=False: lab.__setitem__(k, np.char.add(n, s_[k]) if sd else n)
    m = lab == 'Skin'; q = V[part == parts.index('NeckCord')]; q = q[(np.abs(q[:, 0]) > .03) | (q[:, 2] > 1.39)]; az = lambda p: np.degrees(np.arctan2(np.abs(p[:, 0]), -(p[:, 1] + .05))); A = np.arange(0, 181, 12.); H = np.array([q[np.argsort(np.abs(az(q) - x))[:14], 2].mean() for x in A]); hz = np.interp(az(c), A, H)      # the seam between head and body runs under the necklace
    arm = sh('UpperArm', 'Forearm', '_Hand', 'Finger'); wr = [g['pos'][names.index(f'B_{q}_Hand')] for q in 'LR']; el = [g['pos'][names.index(f'B_{q}_Forearm')] for q in 'LR']; u = [(w - e) / np.linalg.norm(w - e) for w, e in zip(wr, el)]; beyond = np.where(c[:, 0] > 0, (c - wr[0]) @ u[0], (c - wr[1]) @ u[1])
    put(m, 'Torso'); wide = np.hypot(V[F][:, :, 0], V[F][:, :, 1] + .05).max(1); put(m & (arm < .3) & ((c[:, 2] > 1.53) | (c[:, 2] > hz) & (wide < .20)), 'Head'); put(m & (arm > .5), 'Arm', True); put(m & (arm > .5) & (beyond > -.020), 'Hand', True); put(m & (arm < .3) & (c[:, 2] < .93) & (sh('Thigh', 'Calf', 'Foot', 'Toe') > .5), 'Leg', True); put(m & (c[:, 2] < .20), 'Foot', True)
    for n in sets.PAIRS: put(lab == n, n, True)
    base = np.array([x.split('.')[0] for x in lab]); mine = np.array([sets.which_of(x) for x in lab]) == which
fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]; print({str(n): (int((lab == n).sum()), round(float(ar[lab == n].sum() / 2), 3)) for n in np.unique(lab)}); inn = np.isin(base, sets.LINING)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; grp = np.zeros(len(F), int)
    if name == which == 'Body':      # limbs are pieces of their own: no chart runs from the trunk into them
        for j, q in enumerate((('Arm.L', 'Hand.L'), ('Arm.R', 'Hand.R'), ('Leg.L', 'Foot.L'), ('Leg.R', 'Foot.R'))): grp[np.isin(lab, q)] = j + 1
    key = f + len(V) * grp[k][:, None]; u, i = np.unique(key, return_inverse=True); u = u % len(V); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(k).astype('i4'))
    if name != which: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE'); print('group', n, int(faces.sum()))
    b_, ce, n_ = base[k], c[k], fu[k]
    if which == 'Head': face = (b_ == 'Eye') | (b_ == 'Head') & (ce[:, 1] < -.10) & (ce[:, 2] > 1.47); group('FACE', face); group('LESS', (b_ == 'Head') & ~face & ((ce[:, 1] > .0) & (ce[:, 2] < 1.70) | (ce[:, 2] < 1.47))); r = ce - [0, -.045, 0]; back = (b_ == 'Hair') & ((r[:, :2] * n_[:, :2]).sum(1) < 0); group('INNER', back)
    elif which == 'Body': group('HAND', b_ == 'Hand'); group('CHEST', (b_ == 'Torso') & (ce[:, 1] < -.05) & (ce[:, 2] > 1.0)); group('LINE', inn[k]); group('SOLE', b_ == 'Sole'); group('UNDER', (b_ == 'Torso') & (ce[:, 2] < .96) | (b_ == 'Leg') & (ce[:, 2] < .40))
    return o
o = make(which, mine); other = make('Other', ~mine) if (~mine).any() else None; bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.8, group_factors=dict(LESS=.55, INNER=.40), seam_rounds=2, weld=0) if which == 'Head' else dict(group_factors=dict(HAND=1.35, CHEST=1.10, LINE=.30, SOLE=.40, UNDER=.45), seam_rounds=2, weld=0) if which == 'Body' else dict(seam_rounds=0)
rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=3 if which == 'Body' else 3, cut_closed=True, vis_objects=[other] if other else [], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else dict(sparrow_seconds=90, sparrow_runs=5, **({} if which == 'Rock' else dict(sparrow_fill=.72)))))
bpy.context.view_layer.update(); print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}{"_try" if TRY else ""}.json').write_text(json.dumps(rep, default=str))
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices
pid = np.unique(np.c_[np.round(V * 2e4), part[:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    lim = {'Sole': .4, 'Disc': .3, 'Boulder': .9135}.get(base[i], -.95)
    for k in range(3): q = np.array(at[pid[ri[r, k]]]); q = q[(fu[q] @ fu[i] > lim)]; s = fnn[q].sum(0) if len(q) else fnn[i]; l = np.linalg.norm(s); n[r, k] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
if which == 'Head':      # shading of the detailed head on the game mesh: no star of facets round eye, nose and mouth
    from geo import Tree
    z = np.load(SRC / 'high.npz') if (SRC / 'high.npz').exists() else np.load(SRC / 'skin.npz'); T_ = Tree(z['Skin|v'], z['Skin|f']); m = lab[fid] == 'Head'; hn = un(T_.near(V[ri[m]].reshape(-1, 3), .02)[4].reshape(-1, 3, 3)); good = ((hn * n[m]).sum(2) > .55) & (V[ri[m]][:, :, 2] > 1.45); q = n[m]; q[good] = un(.4 * q[good] + .6 * hn[good]); n[m] = q; print('normals of the detailed head', round(float(good.mean()), 3))
np.savez(OUT / f'geo_{which}.npz', v=V, f=ri, uv=uv[lp], n=n, lab=lab[fid], inn=inn[fid], fid=fid)
t = uv[lp]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; au = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; a3 = ar[fid] / 2; S = 2048 if which == 'Body' else 1024; de = np.sqrt(au / np.maximum(a3, 1e-12)) * S; ok = ~inn[fid]; o_ = np.argsort(de[ok]); cs = np.cumsum(a3[ok][o_]); print('GEO', which, len(ri), 'filled %', round(100 * au.sum(), 1), 'density px/m, median over the surface', round(float(de[ok][o_][np.searchsorted(cs, cs[-1] / 2)])), {str(x): round(float(np.sqrt(au[lab[fid] == x].sum() / a3[lab[fid] == x].sum()) * S)) for x in np.unique(lab[fid])})
