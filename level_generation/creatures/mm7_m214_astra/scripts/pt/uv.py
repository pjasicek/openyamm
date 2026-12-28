"""UVs of one texture set with claude_shared/uv_atlas.py (PartUV, seam pass, sparrow), inside Blender: uv.py -- <Head|Body> [options of unwrap as JSON]. Head (1K): skin of head and neck, eyes, hair; Body (2K): the rest.
Writes geo_<set>.npz beside the frozen rig, once: packing differs from run to run."""
import bpy, sys, json, os
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from common import *
sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; out = F_ / f'geo_{which}.npz'; assert not out.exists() or 'again' in a, 'these UVs are frozen'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; g = rig(); V, F, W = g['v'].astype(float), g['f'].astype(int).copy(), g['w'].astype(float); N = [str(x) for x in g['names']]; mat = g['MT'][g['mat']]; part = g['PN'][g['part']][F[:, 0]]; V0, F0 = V, F.copy(); eye = mat == 'Eye'; hid = np.load(P / 'work/pt/hidden.npy')
def lids():
    """The eyes become islands of their own (sharper); a fan closes each lid opening for the unwrap, so no seam runs from the eye to the temple."""
    global V, W, F
    for s in (1, -1):
        m = np.nonzero(eye & (V[F].mean(1)[:, 0] * s > 0))[0]; ee = {(int(t[j]), int(t[(j + 1) % 3])) for t in F[m] for j in range(3)}; rim = [(p, q) for p, q in ee if (q, p) not in ee]
        r = np.unique(rim); n = len(V); yield from ((p, q, n) for p, q in rim); V = np.vstack([V, V[r].mean(0)]); W = np.vstack([W, W[r].mean(0)]); u = np.unique(F[m]); mp = np.arange(len(V)); mp[u] = len(V) + np.arange(len(u)); V = np.vstack([V, V[u] - [0, .0004, 0]]); W = np.vstack([W, W[u]]); F[m] = mp[F[m]]
fill = np.array(list(lids()), int).reshape(-1, 3); k0 = len(F); F = np.vstack([F, fill]); mat = np.r_[mat, ['fill'] * len(fill)]; part = np.r_[part, ['Head'] * len(fill)]; hid = np.r_[hid, np.zeros(len(fill), bool)]; eye = np.r_[eye, np.zeros(len(fill), bool)]; c = V[F].mean(1); print('lids closed with', len(fill), 'triangles')
hd = np.isin(part, ('Head', 'Neck')) & np.isin(mat, ('Skin', 'Eye', 'Hair', 'fill'))
def make(name, k): f = F[k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assert len(me.polygons) == len(f); return o, u, f
k = np.nonzero(hd if which == 'Head' else ~hd)[0]; o, u, f = make(which, k); other = make('Other', np.setdiff1d(np.arange(len(F)), k))[0]; ix = np.full(len(V), -1); ix[u] = np.arange(len(u)); w, v, mt, pt, hi = W[u], V[u], mat[k], part[k], hid[k]
def vert(m): r = np.zeros(len(u), bool); r[ix[f[m]].ravel()] = True; return r
for j in np.nonzero((w > 0).any(0))[0]:
    q = o.vertex_groups.new(name=N[j]); [q.add([int(i)], float(w[i, j]), 'REPLACE') for i in np.nonzero(w[:, j])[0]]
def group(n, m): q = o.vertex_groups.new(name=n); [q.add([int(i)], 1., 'REPLACE') for i in np.nonzero(m)[0]]; print('group', n, int(m.sum()))
low = vert(hi) & ~vert(~hi)
if which == 'Head': ez = float(g['eye'][2]); group('U_FACE', vert(mt == 'Skin') & ~vert(eye[k])); group('U_EYE', vert(eye[k])); group('U_IN', low); fac = dict(U_FACE=1.38, U_EYE=2.4, U_IN=.4)
else: group('U_IN', low); group('U_HAND', vert(np.isin(pt, ('Hand.L', 'Hand.R'))) & ~low); group('U_TRIM', vert(np.isin(mt, ('Cord', 'Pin', 'Tooth', 'Fletch', 'fletch', 'copper', 'nock', 'bronze', 'horn', 'wrap', 'Pouch', 'Tab'))) & ~low); fac = dict(U_IN=.4, U_HAND=1.3, U_TRIM=1.08)
t3 = np.array([p.vertices[:] for p in o.data.polygons]); vis = uv_atlas._visibility(o, t3, [other])
if which == 'Head': m = np.isin(mt, ('Skin', 'fill')) & (c[k][:, 1] < -.040) & (c[k][:, 2] > ez - .105); vis[m] = np.maximum(vis[m], .4) * 6      # no seam across the face
opt = {**(dict(seam_stretch=1.6, max_edge_stretch=6., seam_rounds=10) if which == 'Head' else dict(seam_stretch=1.42, max_edge_stretch=3.6, seam_rounds=10)), **(json.loads(a[1]) if len(a) > 1 and a[1][0] == '{' else {})}
bpy.context.view_layer.objects.active = o; o.select_set(True); S = SIZE[which]; rep = uv_atlas.unwrap(o, size=S, margin_px=2 if which == 'Head' else 4, cut_closed=True, vis=vis, group_factors=fac, **opt); (OUT / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; e = np.array([me.vertices[i].co[:] for p in me.polygons for i in p.vertices]).reshape(-1, 3, 3); assert np.abs(e - V[f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); q = mt != 'fill'; uv, tri = uv[q], k[q]; mt, pt, hi = mt[q], pt[q], hi[q]; np.savez(out, v=V0, f=F0[tri], uv=uv, n=nrm(g['n'].astype(float))[F0[tri]], tri=tri, part=g['part'][F0[tri][:, 0]], mat=g['mat'][tri], hid=hi)
e = V0[F0[tri]]; a3 = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); a2 = np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1])); print(f'COVER {which} {a2.sum() / 2:.3f}, seen {a2[~hi].sum() / 2:.3f}, px per metre of what is seen {S * (a2[~hi].sum() / a3[~hi].sum()) ** .5:.0f}')
for x in np.unique(mt): m = (mt == x) & ~hi; m.any() and print(f'  {x:9s} {S * (a2[m].sum() / a3[m].sum()) ** .5:6.0f} px per metre')
if which == 'Head':
    fm = np.nonzero(mt == 'Skin')[0]; ed = {}; L = Lf = 0.
    for i in fm:
        for j in range(3): x, y = int(F0[tri[i], j]), int(F0[tri[i], (j + 1) % 3]); p = (uv[i, j], uv[i, (j + 1) % 3]); ed.setdefault((min(x, y), max(x, y)), []).append(p if x < y else p[::-1])
    for (x, y), s in ed.items():
        if len(s) == 2 and max(np.abs(s[0][0] - s[1][0]).max(), np.abs(s[0][1] - s[1][1]).max()) > 1e-5: l = np.linalg.norm(V0[x] - V0[y]); L += l; m = (V0[x] + V0[y]) / 2; Lf += l * (m[1] < -.055 and m[2] > ez - .10)
    print(f'SEAMS on the head {L * 1000:.0f} mm, across the face {Lf * 1000:.0f} mm')
print('UV', which, json.dumps({k_: v_ for k_, v_ in rep.items() if k_ in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'charts', 'seams', 'stretch')}, default=str)[:700])
