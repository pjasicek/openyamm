"""UVs of one texture set with claude_shared/uv_atlas.py (PartUV, seam pass, sparrow): blender -b -P uv.py -- <Head|Body> [out folder, default work/uv_trial] [options of unwrap as JSON].
TRIAL ONLY until the lead's word; then the result goes to work/uv with a file FROZEN beside it, and this script must not write there again.
Head = face, neck, hair, beard, helmet (1K); Body = everything else (2K). Writes geo_<set>.npz (v, f, uv per corner, tri = triangle of work/rig.npz, part) and uv_<set>.json."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; out = Path(a[1]) if len(a) > 1 else P / 'work/uv_trial'; out.mkdir(parents=True, exist_ok=True); assert not (out / 'FROZEN').exists(), 'these UVs are frozen'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; g = np.load(P / 'work/rig.npz'); V, F, W = g['v'].astype(float), g['f'], g['w']; N = [str(x) for x in g['names']]; part = np.array([str(x) for x in g['parts']])[g['part']][F[:, 0]]; base = np.array([x.split('.')[0] for x in part])
HEAD = ('Skin', 'Eye', 'Brow', 'Moustache', 'Beard', 'Hair', 'HairCap', 'HairRings', 'Helm', 'Band', 'BandStud', 'Knob', 'Spike'); hd = np.isin(base, HEAD); assert set(HEAD) <= set(base), set(HEAD) - set(base); print('parts of the body set', sorted(set(base[~hd])))
def make(name, k):
    f = F[k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assert len(me.polygons) == len(f); return o, u, f
k = np.nonzero(hd if which == 'Head' else ~hd)[0]; o, u, f = make(which, k); other = make('Other', np.setdiff1d(np.arange(len(F)), k))[0]; ix = np.full(len(V), -1); ix[u] = np.arange(len(u)); w, v, pt = W[u], V[u], base[k]
def vert(m): r = np.zeros(len(u), bool); r[ix[f[m]].ravel()] = True; return r
for j in np.nonzero((w > 0).any(0))[0]:
    q = o.vertex_groups.new(name=N[j]); [q.add([int(i)], float(w[i, j]), 'REPLACE') for i in np.nonzero(w[:, j])[0]]
def group(n, m): q = o.vertex_groups.new(name=n); [q.add([int(i)], 1., 'REPLACE') for i in np.nonzero(m)[0]]; print('group', n, int(m.sum()))
if which == 'Head': group('U_FACE', vert(pt == 'Skin') & (v[:, 1] < -.060) & (v[:, 2] > 1.12)); group('U_EYE', vert(pt == 'Eye')); group('U_DOME', vert(np.isin(pt, ('Helm', 'Spike', 'Knob')))); fac = dict(U_FACE=1.7, U_EYE=2., U_DOME=.8)
else: group('U_HAND', vert(pt == 'Hand')); group('U_BRASS', vert(np.isin(pt, ('Buckle', 'CollarStud')))); group('U_SOLE', vert(pt == 'BootSole')); fac = dict(U_HAND=1.35, U_BRASS=1.3, U_SOLE=.5)
tri = np.array([p.vertices[:] for p in o.data.polygons]); vis = uv_atlas._visibility(o, tri, [other]); c = V[f].mean(1)
if which == 'Head': m = (pt == 'Skin') & (c[:, 1] < -.060); vis[m] = np.maximum(vis[m], .4) * 6      # no seam across the face
else: m = np.isin(pt, ('Tunic', 'Skirt')) & (c[:, 1] < 0); vis[m] = np.maximum(vis[m], .4) * 3       # nor down the front of the tunic
opt = {**dict(seam_stretch=1.5, max_edge_stretch=4., seam_rounds=10), **(json.loads(a[2]) if len(a) > 2 else {})}
bpy.context.view_layer.objects.active = o; o.select_set(True); S = 1024 if which == 'Head' else 2048; rep = uv_atlas.unwrap(o, size=S, margin_px=2 if which == 'Head' else 4, cut_closed=True, vis=vis, group_factors=fac, **opt); (out / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; e = np.array([me.vertices[i].co[:] for p in me.polygons for i in p.vertices]).reshape(-1, 3, 3); assert np.abs(e - V[f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); np.savez(out / f'geo_{which}.npz', v=V, f=f, uv=uv, tri=k, part=part[k])
e = V[f]; a3 = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); a2 = np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
for x in np.unique(pt): m = pt == x; print(f'  {x:10s} {S * (a2[m].sum() / a3[m].sum()) ** .5:6.0f} px per metre')
print('UV', which, json.dumps({k_: v_ for k_, v_ in rep.items() if k_ in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams', 'stretch')}, default=str)[:900])
