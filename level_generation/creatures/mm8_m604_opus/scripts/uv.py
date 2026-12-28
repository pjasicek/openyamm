"""Step 10 (Blender): three texture sets, Head (head, eyes, teeth, hair), Body (all else) and Sword, each unwrapped with claude_shared/uv_atlas.py. uv.py <Body|Head|Sword> [quick].
Reads work/frozen; writes work/frozen/geo_<set>.npz (v, f = rig vertex per corner, fid = rig triangle, lab = name per triangle, n corner normals, uv, inn = linings). FROZEN once that file exists."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'claude_shared'), str(P / 'scripts')]; import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; OUT = P / ('work/tmp' if 'quick' in a else 'work/frozen'); assert not (P / f'work/frozen/geo_{which}.npz').exists(), 'frozen'
def tri(f): t = f[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3) if f.shape[1] == 4 else f; return t[(t.min(1) >= 0) & (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
if which == 'Sword':
    z = np.load(P / 'work/frozen/sword_lo.npz'); parts = ['Blade', 'Hilt']; nb = len(z['Blade|v']); V = np.vstack([z['Blade|v'], z['Hilt|v']]).astype(float); F = np.vstack([tri(z['Blade|f']), tri(z['Hilt|f']) + nb]); part = np.r_[np.zeros(nb, int), np.ones(len(z['Hilt|v']), int)]; lab = np.array(parts)[part[F[:, 0]]].astype('U24')
else:
    g = dict(np.load(P / 'work/frozen/rig.npz', allow_pickle=True)); parts = [str(x) for x in g['parts']]; names = [str(x) for x in g['names']]; F, V, W, part = g['f'], g['v'].astype(float), g['w'], g['part']; lab = np.array(parts)[part[F[:, 0]]].astype('U24')
c = V[F].mean(1); s_ = np.where(c[:, 0] > 0, '.L', '.R'); inn = np.zeros(len(F), bool)
if which != 'Sword':
    grp = lambda *k: W[:, [i for i, n in enumerate(names) if any(q in n for q in k)]].sum(1)[F].mean(1); arm, hand, leg, foot = grp('UpperArm', 'Forearm', '_Hand', 'Finger'), grp('_Hand', 'Finger'), grp('Thigh', 'Calf', 'Foot', 'Toe'), grp('Foot', 'Toe'); m = lab == 'Skin'; lab[m] = 'Torso'
    for q, n in ((arm, 'Arm'), (hand, 'Hand'), (leg, 'Leg'), (foot, 'Foot')): k = m & (q > .5); lab[k] = np.char.add(n, s_[k])
    for n in ('Armlet', 'AnkleRing'): k = lab == n; lab[k] = np.char.add(n, s_[k])
    for n in ('Mantle', 'LoinF', 'LoinB'):      # two shells: the first half of the points is the outside, the second the lining
        i0 = np.flatnonzero(part == parts.index(n)); lo = i0[0] + len(i0) // 2; k = lab == n; kk = k & (F.min(1) >= lo); lab[kk] = n + 'In'; inn |= kk; q = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); print(n, 'outside', int((k & ~kk).sum()), 'lining', int(kk.sum()), 'mean normal z', q[k & (F.max(1) < lo)].sum(0).round(4), q[kk].sum(0).round(4))
HEAD = ('Head', 'Eye', 'Teeth', 'Hair'); base = np.array([x.split('.')[0] for x in lab]); mine = np.ones(len(F), bool) if which == 'Sword' else np.isin(base, HEAD) == (which == 'Head'); fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(k).astype('i4'))
    if name != which: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE'); print('group', n, int(faces.sum()))
    b_, l, ce = base[k], inn[k], c[k]
    if which == 'Head': fr = (b_ == 'Eye') | (b_ == 'Head') & (ce[:, 1] < -.13) & (ce[:, 2] > 1.70); group('FACE', fr); group('LESS', (b_ == 'Head') & (ce[:, 2] < 1.70)); group('HAIR', b_ == 'Hair'); group('TINY', b_ == 'Teeth')
    elif which == 'Body': group('LINE', l); group('HAND', b_ == 'Hand'); group('TRIM', np.isin(b_, ('Belt', 'Stone', 'Chain', 'Knee', 'Armlet', 'AnkleRing'))); group('HIDDEN', (b_ == 'Torso') & ((ce[:, 2] > 1.56) | (ce[:, 2] > 1.20) & (ce[:, 2] < 1.29))); group('FOOT', b_ == 'Foot')
    return o
o = make(which, mine); other = make('Other', ~mine) if (~mine).any() else None; bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.7, group_factors=dict(LESS=.5, TINY=.8, HAIR=.6)) if which == 'Head' else dict(group_factors=dict(LINE=.62, HAND=1.15, TRIM=1.18, HIDDEN=.42, FOOT=.95)) if which == 'Body' else {}
rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=4 if which == 'Body' else 3, cut_closed=True, vis_objects=[other] if other else [], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else dict(sparrow_runs=5, sparrow_seconds=100) if which == 'Body' else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices
fam = np.where(np.isin(np.array(parts)[part], ('Skin', 'Head')), 99, part); pid = np.unique(np.c_[np.round(V * 2e4), fam[:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]      # head and neck shade as one skin
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
SHARP = dict(Belt=.45, Stone=.6, Knee=.62, Blade=.55, Hilt=.2, Mantle=-.1, MantleIn=-.1, LoinF=-.1, LoinFIn=-.1, LoinB=-.1, LoinBIn=-.1, Ends=.1, Teeth=.3); n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    lim = SHARP.get(base[i], -.95)
    for k in range(3): q = np.array(at[pid[ri[r, k]]]); q = q[(fu[q] @ fu[i] > lim)]; s = fnn[q].sum(0) if len(q) else fnn[i]; l = np.linalg.norm(s); n[r, k] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
np.savez(OUT / f'geo_{which}.npz', v=V, f=ri, uv=uv[lp], n=n, lab=lab[fid], inn=inn[fid], fid=fid); print('GEO', which, len(ri), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), dict(zip(*np.unique(lab[fid], return_counts=True))))
