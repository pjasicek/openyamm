"""Step 8 (Blender): two texture sets, Head (skin of head and neck, eyes, mouth) and Body (all else), each unwrapped with claude_shared/uv_atlas.py. uv.py <Body|Head> [quick] [try].
Reads work/frozen; writes work/frozen/geo_<set>.npz (v, f = rig vertex per corner, fid = rig triangle, lab = name per triangle, n corner normals, uv, inn = linings). FROZEN once that file exists. 'try' reads work/rig.npz and writes work/tmp/geo_<set>.npz.
The tufts of the vest have no UVs of their own: tuftuv.py lays them on the hide beside their root."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'claude_shared'), str(P / 'scripts')]; import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; TRY = 'try' in a; OUT = P / ('work/tmp' if TRY else 'work/frozen'); assert TRY or not (OUT / f'geo_{which}.npz').exists(), 'frozen'
g = dict(np.load(P / ('work/rig.npz' if TRY else 'work/frozen/rig.npz'), allow_pickle=True)); parts = [str(x) for x in g['parts']]; names = [str(x) for x in g['names']]; F, V, W = g['f'], g['v'].astype(float), g['w']; lab = np.array(parts)[g['part'][F[:, 0]]].astype('U24'); c = V[F].mean(1)
grp = lambda *k: W[:, [i for i, n in enumerate(names) if any(q in n for q in k)]].sum(1)[F].mean(1)
arm, hand, leg, foot = grp('UpperArm', 'Forearm', '_Hand', 'Finger'), grp('_Hand', 'Finger'), grp('Thigh', 'Calf', 'Foot', 'Toe'), grp('Foot', 'Toe'); sk = lab == 'Skin'; s_ = np.where(c[:, 0] > 0, '.L', '.R')
hd = sk & (c[:, 2] > 1.560 + .50 * (c[:, 1] + .09)) & (np.abs(c[:, 0]) < .125) & (arm < .3); lab[hd] = 'Head'; m = sk & ~hd; lab[m] = 'Torso'
for q, n in ((arm, 'Arm'), (hand, 'Hand'), (leg, 'Leg'), (foot, 'Foot')): k = m & (q > .5); lab[k] = np.char.add(n, s_[k])
HEAD = ('Head', 'Eye', 'Mouth', 'TeethUp', 'TeethLow', 'GumUp', 'GumLow', 'Tongue'); base = np.array([x.split('.')[0] for x in lab]); mine = np.isin(base, HEAD) == (which == 'Head'); mine &= base != 'Tufts'; fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]
inn = np.isin(base, ('VestIn', 'TrousersIn', 'Mouth'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(k).astype('i4'))
    if name != which: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    b_, l, ce = base[k], inn[k], c[k]
    if which == 'Head': group('FACE', (b_ == 'Eye') | (b_ == 'Head') & (ce[:, 1] < -.145) & (ce[:, 2] > 1.60)); group('LESS', (b_ == 'Head') & ((ce[:, 1] > -.06) | (ce[:, 2] < 1.60)) & (np.abs(ce[:, 0]) < .088)); group('TINY', np.isin(b_, ('Mouth', 'Tongue', 'GumUp', 'GumLow')))
    else: group('LINE', l); group('HAND', b_ == 'Hand'); group('TRIM', np.isin(b_, ('Clasp', 'Spine1', 'Spine2', 'Spine3', 'Foot'))); group('CLOTH', b_ == 'Trousers'); group('BELT', b_ == 'Belt'); group('THIGH', (b_ == 'Leg') & (ce[:, 2] > .64)); group('CHEST', (b_ == 'Torso') & (ce[:, 1] < -.03) & (np.abs(ce[:, 0]) < .13)); group('HIDDEN', (b_ == 'Torso') & ((ce[:, 1] > .05) & (ce[:, 2] > 1.25) | (ce[:, 2] < 1.07)))
    return o
o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.7, group_factors=dict(LESS=.62, TINY=.6)) if which == 'Head' else dict(group_factors=dict(LINE=.30, HAND=1.30, TRIM=1.10, CHEST=1.10, HIDDEN=.36, CLOTH=.90, BELT=.88, THIGH=.45))
rep = uv_atlas.unwrap(o, size=1024 if which == 'Head' else 2048, margin_px=3 if which == 'Head' else 4, cut_closed=True, vis_objects=[other], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else dict(sparrow_runs=5, sparrow_seconds=100) if which == 'Body' else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices
pid = np.unique(np.c_[np.round(V * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    lim = .35 if base[i] in ('Belt', 'Clasp') else .2 if base[i] == 'Web' else -.1 if base[i] in ('Vest', 'VestIn', 'Trousers', 'TrousersIn') else -.95
    for k in range(3): q = np.array(at[pid[ri[r, k]]]); q = q[(fu[q] @ fu[i] > lim)]; s = fnn[q].sum(0) if len(q) else fnn[i]; l = np.linalg.norm(s); n[r, k] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
from geo import Mesh, Tree      # shading of the detailed skin: no facets in cheeks, chest and limbs
sk_ = Mesh.load(P / ('work/skinn.npz' if TRY else 'work/frozen/skin.npz')).p['Skin']; T_ = Tree(sk_[0], sk_[1]); m = np.isin(base[fid], ('Head', 'Torso', 'Arm', 'Hand', 'Leg', 'Foot')); hn = T_.near(V[ri[m]].reshape(-1, 3))[4].reshape(-1, 3, 3); hn /= np.maximum(np.linalg.norm(hn, axis=2, keepdims=True), 1e-9); q = n[m]; good = (hn * q).sum(2) > .60; q[good] = hn[good]; n[m] = q; print('normals of the detailed skin', round(float(good.mean()), 3))
np.savez(OUT / f'geo_{which}.npz', v=V, f=ri, uv=uv[lp], n=n, lab=lab[fid], inn=inn[fid], fid=fid); print('GEO', which, len(ri), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), dict(zip(*np.unique(lab[fid], return_counts=True))))
