"""Step 6 (Blender): two texture sets, Head (skin above the collar, eyes) and Body (all else), each unwrapped with claude_shared/uv_atlas.py. uv.py <Body|Head> [quick] [try].
Reads work/frozen; writes work/frozen/geo_<set>.npz (v, f = rig vertex per corner, fid = rig triangle, lab = name per triangle, n corner normals, uv). FROZEN once that file exists: packing differs from run to run. 'try' reads work/rig.npz and writes work/tmp/geo_<set>.npz.
The turned copies of cover.py share the UVs of their originals and are added by export.py."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'claude_shared'), str(P / 'scripts')]; import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; TRY = 'try' in a; OUT = P / ('work/tmp' if TRY else 'work/frozen'); assert TRY or not (OUT / f'geo_{which}.npz').exists(), 'frozen'
g = dict(np.load(P / ('work/rig.npz' if TRY else 'work/frozen/rig.npz'), allow_pickle=True)); parts = [str(x) for x in g['parts']]; names = [str(x) for x in g['names']]; F, V, W = g['f'], g['v'].astype(float), g['w']; lab = np.array(parts)[g['part'][F[:, 0]]].astype('U24'); c = V[F].mean(1)
arm = W[:, [i for i, n in enumerate(names) if any(k in n for k in ('UpperArm', 'Forearm', '_Hand', 'Finger'))]].sum(1)[F].mean(1); sk = lab == 'Skin'; hz = 1.452 + .10 * np.clip(c[:, 1] + .02, 0, .2)
lab[sk] = np.where((c[sk, 2] > hz[sk]) & (np.abs(c[sk, 0]) < .115), 'Head', np.where(arm[sk] > .5, np.where(c[sk, 0] > 0, 'Arm.L', 'Arm.R'), 'Torso'))
m = lab == 'Torso'; lab[m & (c[:, 2] < .80)] = np.where(c[m & (c[:, 2] < .80), 0] > 0, 'Leg.L', 'Leg.R'); m = np.char.startswith(lab, 'Leg.') & (c[:, 2] < .22); lab[m] = np.where(c[m, 0] > 0, 'Foot.L', 'Foot.R')
for n in ('Legging', 'ArmBand'): m = lab == n; lab[m] = np.where(c[m, 0] > 0, n + '.L', n + '.R')
m = lab == 'Loin'; lab[m] = np.where(c[m, 1] < 0, 'LoinF', 'LoinB')
base = np.array([x.split('.')[0] for x in lab]); mine = np.isin(base, ('Head', 'Eye')) == (which == 'Head'); fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]
# inner sides of cloth and feathers: they look at the body
inn = np.zeros(len(F), bool); q_ = c - np.array([0, .01, 0]); m = np.isin(base, ('LoinF',)); inn[m] = fu[m, 1] > .2; m = base == 'LoinB'; inn[m] = fu[m, 1] < -.2; m = np.isin(base, ('Cape', 'CapeUnder')); inn[m] = fu[m, 1] < .0
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(k).astype('i4'))
    if name != which: return o
    def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[faces])], 1., 'REPLACE')
    b_, l, ce = base[k], inn[k], c[k]
    if which == 'Head': group('FACE', (b_ == 'Eye') | (ce[:, 1] < -.055) & (ce[:, 2] > 1.49)); group('LESS', (ce[:, 1] > 0) | (ce[:, 2] < 1.47))
    else: group('LINE', l | (b_ == 'CapeUnder')); group('HAND', (b_ == 'Arm') & (np.abs(ce[:, 0]) > .33)); group('CHEST', (b_ == 'Torso') & (ce[:, 1] < -.03) & (ce[:, 2] > .95)); group('HIDDEN', (b_ == 'Torso') & ((ce[:, 1] > .06) & (ce[:, 2] > 1.05) | (ce[:, 2] > .80) & (ce[:, 2] < .92)))
    return o
o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=('FACE',), head_factor=1.9, group_factors=dict(LESS=.55)) if which == 'Head' else dict(group_factors=dict(LINE=.45, HAND=1.35, CHEST=1.12, HIDDEN=.6))
rep = uv_atlas.unwrap(o, size=1024 if which == 'Head' else 2048, margin_px=3 if which == 'Head' else 4, cut_closed=True, vis_objects=[other], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); print('faces', int(mine.sum()), '->', len(f))
ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # corners in the rig's own vertices
pid = np.unique(np.c_[np.round(V * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    lim = .35 if base[i] in ('HipBead', 'Necklace') else -.1 if base[i] in ('LoinF', 'LoinB', 'CapeUnder', 'Cape', 'ArmBand') else -.95
    for k in range(3): q = np.array(at[pid[ri[r, k]]]); q = q[(fu[q] @ fu[i] > lim)]; s = fnn[q].sum(0) if len(q) else fnn[i]; l = np.linalg.norm(s); n[r, k] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
if which == 'Head':      # shading of the detailed head: no star of facets round the eyes
    from geo import Mesh, Tree
    sk_ = Mesh.load(P / ('work/skin.npz' if TRY else 'work/frozen/skin.npz')).p['Skin']; T_ = Tree(sk_[0], sk_[1]); m = lab[fid] == 'Head'; hn = T_.near(V[ri[m]].reshape(-1, 3))[4].reshape(-1, 3, 3); hn /= np.maximum(np.linalg.norm(hn, axis=2, keepdims=True), 1e-9); good = (hn * n[m]).sum(2) > .35; back = V[ri[m]][:, :, 2] < 1.47; q = n[m]; q[good & ~back] = hn[good & ~back]; n[m] = q; print('normals of the detailed head', round(float(good.mean()), 3))
np.savez(OUT / f'geo_{which}.npz', v=V, f=ri, uv=uv[lp], n=n, lab=lab[fid], inn=inn[fid], fid=fid); print('GEO', which, len(ri), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), dict(zip(*np.unique(lab[fid], return_counts=True))))
