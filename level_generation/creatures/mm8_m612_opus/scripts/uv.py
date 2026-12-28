"""Step 11 (Blender): two texture sets, Head (skin above the collar, eyes, teeth, horns, tusks, beard; 1K) and Body (all else; 2K), each unwrapped with claude_shared/uv_atlas.py. uv.py <Body|Head> [quick] [try].
Reads work/frozen; writes work/frozen/geo_<set>.npz (v, f = rig vertex per corner, fid = rig triangle, lab = name per triangle, n corner normals, uv). FROZEN once that file exists: packing differs from run to run. 'try' writes work/tmp/geo_<set>.npz."""
import bpy, json, os, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'claude_shared'), str(P / 'scripts')]; import uv_atlas, sets
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; TRY = 'try' in a; SRC = P / ('work' if TRY else 'work/frozen'); OUT = P / ('work/tmp' if TRY else 'work/frozen'); assert TRY or not (OUT / f'geo_{which}.npz').exists(), 'frozen'
g = dict(np.load(SRC / 'rig.npz', allow_pickle=True)); parts = [str(x) for x in g['parts']]; names = [str(x) for x in g['names']]; F, V, W = g['f'], g['v'].astype(float), g['w']; lab = np.array(parts)[g['part'][F[:, 0]]].astype('U24'); c = V[F].mean(1); sh = lambda *k: W[:, [i for i, n in enumerate(names) if any(x in n for x in k)]].sum(1)[F].mean(1)
sk = lab == 'Skin'; ax = np.abs(c[:, 0]); s_ = np.where(c[:, 0] > 0, '.L', '.R'); put = lambda k, n, sd=False: lab.__setitem__(k, np.char.add(n, s_[k]) if sd else n)
hz = 1.425 - .55 * np.clip(-.03 - c[:, 1], 0, .06) + .25 * np.clip(c[:, 1], 0, .06); arm = sh('UpperArm', 'Forearm', '_Hand', 'Finger'); wr = [g['pos'][names.index(f'B_{q}_Hand')] for q in 'LR']; el = [g['pos'][names.index(f'B_{q}_Forearm')] for q in 'LR']; u = [(w - e) / np.linalg.norm(w - e) for w, e in zip(wr, el)]; beyond = np.where(c[:, 0] > 0, (c - wr[0]) @ u[0], (c - wr[1]) @ u[1])
tail = sh('Tail'); m = sk.copy(); put(m, 'Torso'); put(m & (c[:, 2] > hz) & (sh('Neck', 'Head', 'Jaw') > .55) & (ax < .24), 'Head'); put(m & (arm > .5) & (ax > .17), 'Arm', True); put(m & (arm > .5) & (beyond > -.012), 'Hand', True); tors = lab == 'Torso'
put(tors & (tail > .5), 'TailA'); tj = [g['pos'][names.index(f'B_Tail{i}')] for i in range(1, 11)]; put((lab == 'TailA') & (c[:, 2] < tj[4][2]), 'TailB'); tors = lab == 'Torso'; put(tors & (c[:, 2] < .845) & (sh('Thigh', 'Calf', 'Foot', 'Toe') > .5), 'Leg', True); m = np.char.startswith(lab, 'Leg.') & (c[:, 2] < .165); put(m, 'Foot', True)
base = np.array([x.split('.')[0] for x in lab]); mine = np.isin(base, list(sets.HEAD)) == (which == 'Head'); fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]; print({n: int((lab == n).sum()) for n in np.unique(lab)})
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
SPLIT = os.environ.get('SPLIT', '5'); SEAM = int(os.environ.get('SEAM', 2)); TAG = os.environ.get('TAG', '')
def make(name, k):
    f = F[k]; grp = np.zeros(len(F), int)
    if SPLIT and name == which == 'Body':      # limbs and tail are pieces of their own: no chart may run from the trunk into them (long arms on a chart pack badly)
        for j, q in enumerate((('Arm.L', 'Hand.L'), ('Arm.R', 'Hand.R'), ('Leg.L', 'Foot.L'), ('Leg.R', 'Foot.R'), ('TailA', 'TailB'))[:int(SPLIT)]): grp[np.isin(lab, q)] = j + 1
    if SPLIT and name == which == 'Head': grp[np.load(P / 'work/frozen/bag_fid.npy')] = 1      # the bag of the mouth: its own small charts
    key = f + len(V) * grp[k][:, None]; u, i = np.unique(key, return_inverse=True); u = u % len(V); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(k).astype('i4'))
    if name != which: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    b_, ce = base[k], c[k]
    if which == 'Head': group('FACE', (b_ == 'Eye') | (b_ == 'Head') & ~np.isin(np.flatnonzero(k), np.load(P / 'work/frozen/bag_fid.npy')) & (ce[:, 1] < -.10) & (ce[:, 2] > 1.42)); bag = np.isin(np.flatnonzero(k), np.load(P / 'work/frozen/bag_fid.npy')); group('BAG', bag); group('LESS', (b_ == 'Head') & ~bag & ((ce[:, 1] > .02) & (np.abs(ce[:, 0]) < .09) | (ce[:, 2] < 1.44))); group('MIN', np.isin(b_, ('GumU', 'GumL', 'Goatee')))
    else: group('HAND', b_ == 'Hand'); group('CHEST', (b_ == 'Torso') & (ce[:, 1] < -.05)); group('SMALL', np.isin(b_, ('Leg', 'TailA', 'TailB')))
    return o
o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.8, group_factors=dict(LESS=.6, MIN=.6, BAG=.3), seam_rounds=SEAM, **(dict(weld=0) if SPLIT else {})) if which == 'Head' else dict(group_factors=dict(HAND=1.35, CHEST=1.12, SMALL=.9), seam_rounds=SEAM, **(dict(weld=0) if SPLIT else {}))
rep = uv_atlas.unwrap(o, size=1024 if which == 'Head' else 2048, margin_px=3 if which == 'Head' else 4, cut_closed=True, vis_objects=[other], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else dict(sparrow_seconds=90, sparrow_runs=5, sparrow_fill=.70)))
bpy.context.view_layer.update(); print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices
pid = np.unique(np.c_[np.round(V * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    lim = .3 if base[i] in ('TailArrow',) else -.95
    for k in range(3): q = np.array(at[pid[ri[r, k]]]); q = q[(fu[q] @ fu[i] > lim)]; s = fnn[q].sum(0) if len(q) else fnn[i]; l = np.linalg.norm(s); n[r, k] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
if which == 'Head':      # shading of the detailed head: no star of facets round the eyes
    from geo import Mesh, Tree
    sk_ = Mesh.load(SRC / 'high.npz').p['Skin']; T_ = Tree(sk_[0], sk_[1]); m = lab[fid] == 'Head'; hn = T_.near(V[ri[m]].reshape(-1, 3))[4].reshape(-1, 3, 3); hn /= np.maximum(np.linalg.norm(hn, axis=2, keepdims=True), 1e-9); good = ((hn * n[m]).sum(2) > .45) & (V[ri[m]][:, :, 2] > 1.44); q = n[m]; q[good] = hn[good]; n[m] = q; print('normals of the detailed head', round(float(good.mean()), 3))
np.savez(OUT / f'geo_{which}{TAG}.npz', v=V, f=ri, uv=uv[lp], n=n, lab=lab[fid], inn=np.zeros(len(fid), bool), fid=fid); print('GEO', which, len(ri), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), dict(zip(*np.unique(lab[fid], return_counts=True))))
