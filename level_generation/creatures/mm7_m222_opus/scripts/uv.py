"""UVs of one texture set with claude_shared/uv_atlas.py (PartUV, seam pass, sparrow), inside Blender: uv.py -- <Head|Body> [out folder, default work/uv_trial] [options of unwrap as JSON].
Not frozen before the lead's word; then work/uv holds the frozen result and this script refuses to write there. Head (1K): head, hair, helmet and its inside, comb; Body (2K): all other parts.
Writes geo_<set>.npz (v, f, uv per corner, tri = triangle of work/rig.npz, part), uv_<set>.json and prints density, coverage and seams on the face."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; out = Path(a[1]) if len(a) > 1 else P / 'work/uv_trial'; out.mkdir(parents=True, exist_ok=True); assert not (out / 'FROZEN').exists(), 'these UVs are frozen'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; g = np.load(P / 'work/rig.npz'); V, F, W, eye = g['V'], g['F'].copy(), g['W'], g['eye'] == 1; N = [str(x) for x in g['joints']]; part = np.array([str(x) for x in g['parts']])[g['part'][F[:, 0]]]; V0, F0 = V, g['F']
HEAD = ('head', 'hair', 'helmet', 'under', 'comb')
def lids():
    """The eyes become islands of their own (sharper); a fan closes each lid opening for the unwrap, so no seam runs from the eye to the temple."""
    global V, W, F
    for s in (1, -1):
        m = np.nonzero(eye & (V[F].mean(1)[:, 0] * s > 0))[0]; sk = np.nonzero((part == 'head') & ~eye)[0]; key = {tuple(np.round(p, 6)) for p in V[np.unique(F[m])]}
        e = {(int(t[j]), int(t[(j + 1) % 3])) for t in F[sk] for j in range(3)}; rim = [(q, p) for p, q in e if (q, p) not in e and tuple(np.round(V[p], 6)) in key and tuple(np.round(V[q], 6)) in key]
        if not rim: ee = {(int(t[j]), int(t[(j + 1) % 3])) for t in F[m] for j in range(3)}; rim = [(p, q) for p, q in ee if (q, p) not in ee]
        r = np.unique(rim); n = len(V); yield from ((p, q, n) for p, q in rim); V = np.vstack([V, V[r].mean(0)]); W = np.vstack([W, W[r].mean(0)])
        u = np.unique(F[m]); mp = np.arange(len(V)); mp[u] = len(V) + np.arange(len(u)); V = np.vstack([V, V[u] - [0, .0004, 0]]); W = np.vstack([W, W[u]]); F[m] = mp[F[m]]      # own points, a little in front so that nothing welds them back
fill = np.array(list(lids()), int).reshape(-1, 3); F = np.vstack([F, fill]); part = np.r_[part, ['fill'] * len(fill)]; eye = np.r_[eye, np.zeros(len(fill), bool)]; c = V[F].mean(1); print('lids closed with', len(fill), 'triangles')
hd = np.isin(part, HEAD + ('fill',))
def make(name, k): f = F[k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assert len(me.polygons) == len(f); return o, u, f
k = np.nonzero(hd if which == 'Head' else ~hd)[0]; o, u, f = make(which, k); other = make('Other', np.setdiff1d(np.arange(len(F)), k))[0]; ix = np.full(len(V), -1); ix[u] = np.arange(len(u)); w, v, pt = W[u], V[u], part[k]
def vert(m): r = np.zeros(len(u), bool); r[ix[f[m]].ravel()] = True; return r
for j in np.nonzero((w > 0).any(0))[0]:
    q = o.vertex_groups.new(name=N[j]); [q.add([int(i)], float(w[i, j]), 'REPLACE') for i in np.nonzero(w[:, j])[0]]
def group(n, m): q = o.vertex_groups.new(name=n); [q.add([int(i)], 1., 'REPLACE') for i in np.nonzero(m)[0]]; print('group', n, int(m.sum()))
if which == 'Head':
    group('U_FACE', vert(pt == 'head') & (v[:, 1] < -.045) & (v[:, 2] > 1.42) & ~vert(eye[k])); group('U_EYE', vert(eye[k])); group('U_IN', vert(pt == 'under')); fac = dict(U_FACE=1.6, U_EYE=2.2, U_IN=.35)
else: group('U_SMALL', vert(np.isin(pt, ('belt', 'buckle', 'studs')))); group('U_TASSET', vert(np.isin(pt, ('tasset_L', 'tasset_R', 'plate')))); fac = dict(U_SMALL=1.4, U_TASSET=1.15)
t3 = np.array([p.vertices[:] for p in o.data.polygons]); vis = uv_atlas._visibility(o, t3, [other])
if which == 'Head': m = np.isin(pt, ('head', 'fill')) & (c[k][:, 1] < -.040) & (c[k][:, 2] > 1.43); vis[m] = np.maximum(vis[m], .4) * 6      # no seam across the face
opt = {**(dict(seam_stretch=1.6, max_edge_stretch=6., seam_rounds=10) if which == 'Head' else dict(seam_stretch=1.42, max_edge_stretch=3.6, seam_rounds=10)), **(json.loads(a[2]) if len(a) > 2 else {})}
bpy.context.view_layer.objects.active = o; o.select_set(True); S = 1024 if which == 'Head' else 2048; rep = uv_atlas.unwrap(o, size=S, margin_px=2 if which == 'Head' else 4, cut_closed=True, vis=vis, group_factors=fac, **opt); (out / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; e = np.array([me.vertices[i].co[:] for p in me.polygons for i in p.vertices]).reshape(-1, 3, 3); assert np.abs(e - V[f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); q = pt != 'fill'; uv, tri, pt = uv[q], k[q], pt[q]; np.savez(out / f'geo_{which}.npz', v=V0, f=F0[tri], uv=uv, tri=tri, part=pt)
e = V0[F0[tri]]; a3 = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); a2 = np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1])); print(f'COVER {which} {a2.sum() / 2:.3f}')
for x in np.unique(pt): m = pt == x; print(f'  {x:9s} {S * (a2[m].sum() / a3[m].sum()) ** .5:6.0f} px per metre')
if which == 'Head':
    fm = np.nonzero((pt == 'head') & ~eye[tri])[0]; ed = {}; L = Lf = 0.
    for i in fm:
        for j in range(3): x, y = int(F0[tri[i], j]), int(F0[tri[i], (j + 1) % 3]); p = (uv[i, j], uv[i, (j + 1) % 3]); ed.setdefault((min(x, y), max(x, y)), []).append(p if x < y else p[::-1])
    for (x, y), s in ed.items():
        if len(s) == 2 and max(np.abs(s[0][0] - s[1][0]).max(), np.abs(s[0][1] - s[1][1]).max()) > 1e-5: l = np.linalg.norm(V0[x] - V0[y]); L += l; m = (V0[x] + V0[y]) / 2; Lf += l * (m[1] < -.055 and m[2] > 1.445)
    print(f'SEAMS on the head {L * 1000:.0f} mm, across the face {Lf * 1000:.0f} mm')
print('UV', which, json.dumps({k_: v_ for k_, v_ in rep.items() if k_ in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'charts', 'seams', 'stretch')}, default=str)[:700])
