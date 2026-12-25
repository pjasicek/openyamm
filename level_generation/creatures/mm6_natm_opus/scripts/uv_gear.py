"""Step 6b (Blender): spear and buckler in one 1K set. uv_gear.py [try]: work/frozen/{spear,buckler}.npz -> work/frozen/geo_Gear.npz (as geo_Body; v: laid out for the pictures, the buckler's outside to the front; own: the vertices in their own axes; lab: Spear.* / Buckler.*)."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'claude_shared'), str(P / 'scripts')]; import uv_atlas
from geo import Mesh, tri
TRY = 'try' in sys.argv; src = P / ('work' if TRY else 'work/frozen'); OUT = P / ('work/tmp' if TRY else 'work/frozen'); assert TRY or not (OUT / 'geo_Gear.npz').exists(), 'frozen'
V, F, lab, o = [], [], [], 0
for nm in ('Spear', 'Buckler'):
    for n, (v, f, col) in Mesh.load(src / f'{nm.lower()}.npz').p.items(): f = tri(f); V.append(v); F.append(f + o); lab += [f'{nm}.{n}'] * len(f); o += len(v)
own, F, lab = np.vstack(V), np.vstack(F), np.array(lab); bk = np.zeros(len(own), bool); bk[F[np.char.startswith(lab, 'Buckler')]] = 1; Vd = own.copy(); Vd[bk] = np.c_[own[bk][:, 0], -own[bk][:, 2], own[bk][:, 1]] + [1., 0, 0]      # the buckler stands a metre beside the spear
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('Gear'); w = Vd; seg = np.where(lab == 'Spear.Shaft', np.floor((own[F].mean(1)[:, 2] + .85) / .31).astype(int), 0)      # the long shaft lies in five pieces
F2, w2 = F.copy(), [w]; nx_ = len(w)
for k in range(1, 5): j = seg == k; u, i = np.unique(F[j], return_inverse=True); F2[j] = i.reshape(-1, 3) + nx_; w2.append(w[u] + [0, 3. * k, 0]); nx_ += len(u)
w2 = np.vstack(w2); me.from_pydata(w2.tolist(), [], F2.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('Gear', me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.arange(len(F), dtype='i4'))
def group(n, k): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(F2[k])], 1., 'REPLACE')
group('INSIDE', lab == 'Buckler.Inside'); group('SPEAR', np.char.startswith(lab, 'Spear')); group('SHAFT', lab == 'Spear.Shaft'); bpy.context.view_layer.objects.active = o; o.select_set(True)
rep = uv_atlas.unwrap(o, size=1024, margin_px=4, cut_closed=True, group_factors=dict(INSIDE=.55, SPEAR=1.0, SHAFT=.75)); print('UV Gear', json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'coverage', 'islands', 'fill', 'use', 'charts')}, default=str)[:600])
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons])
ri = F[fid]; d = np.linalg.norm(w2[F2[fid]][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)
fnn = np.cross(Vd[F[:, 1]] - Vd[F[:, 0]], Vd[F[:, 2]] - Vd[F[:, 0]]); fu = fnn / np.maximum(np.linalg.norm(fnn, axis=1), 1e-14)[:, None]; pid = np.unique(np.c_[np.round(w * 2e4), np.unique(lab, return_inverse=True)[1][np.array([np.flatnonzero((F == i).any(1))[0] for i in range(len(w))])][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = [[] for _ in range(pid.max() + 1)]
for i in range(len(F)): [at[pid[x]].append(i) for x in F[i]]
n = np.empty((len(ri), 3, 3))
for r, i in enumerate(fid):
    for k in range(3): q = np.array(at[pid[ri[r, k]]]); q = q[fu[q] @ fu[i] > .5]; s = fnn[q].sum(0); n[r, k] = s / max(np.linalg.norm(s), 1e-14)
np.savez(OUT / 'geo_Gear.npz', v=Vd, own=own, f=ri, uv=uv[lp], n=n, lab=lab[fid], inn=np.zeros(len(ri), bool), fid=fid); print('GEO Gear', len(ri), uv.min(0).round(3), uv.max(0).round(3))
