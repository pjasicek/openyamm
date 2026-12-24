"""UVs of one texture set with claude_shared/uv_atlas.py (PartUV, seam pass, sparrow), inside Blender: uv.py -- <Head|Body> [out folder, default work/uv_trial] [options of unwrap as JSON]. Not frozen before the lead's word; then the
folder work/uv holds the frozen result and this script must not write there again. Writes geo_<set>.npz (v, f, uv per corner, tri = triangle of work/rig.npz, part), uv_<set>.json, uv_<set>.png.
Seams: a face counts as visible as uv_atlas measures it, times eight on and beside a painted vine (vines.py), so charts are joined there first and tubes are cut on the inner side."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; out = Path(a[1]) if len(a) > 1 else P / 'work/uv_trial'; out.mkdir(parents=True, exist_ok=True); assert not (out / 'FROZEN').exists(), 'these UVs are frozen'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; g = np.load(P / 'work/rig.npz'); V, F, W, eye = g['V'], g['F'], g['W'], g['eye'] == 1; N = [str(x) for x in g['joints']]; part = np.array([str(x) for x in g['parts']])[g['part']][F[:, 0]]
def mouth():
    """Triangles over the slit between the lips, only for the unwrap: with it closed no seam has to run from the mouth over the chin."""
    e = {(int(t[j]), int(t[(j + 1) % 3])) for t in F[part == 'skin'] for j in range(3)}; b = {p: q for p, q in e if (q, p) not in e}; s = next(p for p in b if abs(V[p][0]) < .001 and 1.48 < V[p][2] < 1.52); L = [s]
    while b[L[-1]] != s: L.append(b[L[-1]])
    i = int(np.argmin(V[L][:, 0])); L = L[i:] + L[:i]; j = int(np.argmax(V[L][:, 0])); A, B = L[:j + 1], [L[0]] + L[:j - 1:-1]; T = []; p = q = 0      # both rims from corner to corner
    while p < len(A) - 1 or q < len(B) - 1:
        if q == len(B) - 1 or (p < len(A) - 1 and V[A[p + 1]][0] <= V[B[q + 1]][0]): T.append((A[p + 1], A[p], B[q])); p += 1
        else: T.append((A[p], B[q], B[q + 1])); q += 1
    return np.array([t for t in T if len(set(t)) == 3])
def lids():
    """The eyes become islands of their own (sharper), a fan closes each lid opening for the unwrap: no seam runs from the eye to the temple."""
    global V, W, F
    for s in (1, -1):
        m = np.nonzero(eye & (V[F].mean(1)[:, 0] * s > 0))[0]; e = {(int(t[j]), int(t[(j + 1) % 3])) for t in F[m] for j in range(3)}; rim = [(p, q) for p, q in e if (q, p) not in e]; r = np.unique(rim); n = len(V)
        yield from ((p, q, n) for p, q in rim); V = np.vstack([V, V[r].mean(0)]); W = np.vstack([W, W[r].mean(0)])
        u = np.unique(F[m]); mp = np.arange(len(V)); mp[u] = len(V) + np.arange(len(u)); V = np.vstack([V, V[u] - [0, .0004, 0]]); W = np.vstack([W, W[u]]); F[m] = mp[F[m]]      # own points, a little in front so that nothing welds them back
F0, V0 = F.copy(), V; opt = json.loads(a[2]) if len(a) > 2 else {}; M_ = np.vstack([mouth()] + ([np.array(list(lids()), int)] if opt.pop('lids', True) else [])); F = np.vstack([F, M_]); part = np.r_[part, ['fill'] * len(M_)]; eye = np.r_[eye, np.zeros(len(M_), bool)]; c = V[F].mean(1); print('mouth and lids closed with', len(M_), 'triangles')
near = np.full(len(F), -9.); q = np.load(P / 'work/vines.npz')['near']; near[:len(q)] = q; assert (part[:len(q)] == 'skin').all() and (part == 'skin').sum() == len(q)
NECK = 1.434; hd = np.isin(part, ('hair', 'band', 'stalks', 'twigs', 'fill')) | ((part == 'skin') & (c[:, 2] > NECK))      # the head's set ends under the jaw, behind under the hair
lf = np.nonzero(part == 'twigs')[0]; LEAVES = 16; own = lf[:2 * LEAVES]; rest = lf[2 * LEAVES:]; again = np.zeros(len(F), bool); again[rest] = True      # sixteen painted leaves, all others use them again
def make(name, k): f = F[k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assert len(me.polygons) == len(f); return o, u, f
k = np.nonzero(hd & ~again if which == 'Head' else ~hd)[0]; o, u, f = make(which, k); rk = np.setdiff1d(np.arange(len(F)), np.r_[k, np.nonzero(part == 'twigs')[0]]); other = make('Other', rk)[0]; ix = np.full(len(V), -1); ix[u] = np.arange(len(u)); w = W[u]; v = V[u]; pt = part[k]
def vert(m): r = np.zeros(len(u), bool); r[ix[f[m]].ravel()] = True; return r
for j in np.nonzero((w > 0).any(0))[0]:
    q = o.vertex_groups.new(name=N[j]); [q.add([int(i)], float(w[i, j]), 'REPLACE') for i in np.nonzero(w[:, j])[0]]
def group(n, m): q = o.vertex_groups.new(name=n); [q.add([int(i)], 1., 'REPLACE') for i in np.nonzero(m)[0]]; print('group', n, int(m.sum()))
if which == 'Head': group('U_FACE', vert(pt == 'skin') & (v[:, 1] < -.050) & (v[:, 2] > 1.455) & ~vert(eye[k])); group('U_EYE', vert(eye[k])); group('U_LEAF', vert(pt == 'twigs')); group('U_STALK', vert(pt == 'stalks')); fac = dict(U_FACE=1.6, U_EYE=2.2, U_LEAF=1.5, U_STALK=.5)
else: hand = w[:, [i for i, n in enumerate(N) if 'Hand' in n or 'Finger' in n or 'Thumb' in n]].sum(1) > .5; group('U_HAND', vert(pt == 'skin') & hand); group('U_GEM', vert(np.isin(pt, ('gem', 'mount')))); group('U_FOOT', vert(pt == 'skin') & (v[:, 2] < .07)); fac = dict(U_HAND=1.35, U_GEM=2., U_FOOT=.9)
tri = np.array([p.vertices[:] for p in o.data.polygons]); vis = uv_atlas._visibility(o, tri, [other]); vis = np.where(near[k] > -.012, np.maximum(vis, .4) * 8, vis)
if which == 'Head': m = np.isin(pt, ('skin', 'fill')) & (c[k][:, 1] < -.040) & (c[k][:, 2] > 1.462); vis[m] = np.maximum(vis[m], .4) * 6      # no seam across the face
opt = {**(dict(seam_stretch=1.6, max_edge_stretch=6., seam_rounds=10) if which == 'Head' else dict(seam_stretch=1.42, max_edge_stretch=3.6, seam_rounds=10)), **opt}
bpy.context.view_layer.objects.active = o; o.select_set(True); S = 1024 if which == 'Head' else 2048; rep = uv_atlas.unwrap(o, size=S, margin_px=2 if which == 'Head' else 4, cut_closed=True, vis=vis, group_factors=fac, **opt); (out / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; e = np.array([me.vertices[i].co[:] for p in me.polygons for i in p.vertices]).reshape(-1, 3, 3); assert np.abs(e - V[f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); tri = k
if which == 'Head': b = uv[np.searchsorted(k, own)].reshape(LEAVES, 2, 3, 2); n = len(rest) // 2; uv = np.r_[uv, b[np.arange(n) * 7 % LEAVES].reshape(-1, 3, 2)]; tri = np.r_[k, rest]
uv, tri = uv[part[tri] != 'fill'], tri[part[tri] != 'fill']; F, V = F0, V0; np.savez(out / f'geo_{which}.npz', v=V, f=F[tri], uv=uv, tri=tri, part=part[tri], near=near[tri])
# report: density and how much vine is cut
e = V[F[tri]]; a3 = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); t = uv; a2 = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1]))
for x in np.unique(part[tri]): m = part[tri] == x; print(f'  {x:9s} {S * (a2[m].sum() / a3[m].sum()) ** .5:6.0f} px per metre')
ed = {}; L = T = 0.; pic = []
for i, (fa, ta) in enumerate(zip(F[tri], uv)):
    if part[tri[i]] != 'skin': continue
    for j in range(3): a_, b_ = int(fa[j]), int(fa[(j + 1) % 3]); p = (ta[j], ta[(j + 1) % 3]) if a_ < b_ else (ta[(j + 1) % 3], ta[j]); ed.setdefault((min(a_, b_), max(a_, b_)), []).append((i, p))
for (a_, b_), s in ed.items():
    if len(s) == 2:
        l = np.linalg.norm(V[a_] - V[b_]); cut = max(np.abs(s[0][1][0] - s[1][1][0]).max(), np.abs(s[0][1][1] - s[1][1][1]).max()) > 1e-5; on = max(near[tri[s[0][0]]], near[tri[s[1][0]]]) > 0
        if cut: pic.append((a_, b_, on)); L += l; T += l * on
print(f'SEAMS on skin {L:.2f} m, on a vine {T * 1000:.0f} mm'); np.savez(out / f'seams_{which}.npz', e=np.array(pic, int).reshape(-1, 3))
print('UV', which, json.dumps({k_: v_ for k_, v_ in rep.items() if k_ in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams', 'stretch')}, default=str)[:900])
