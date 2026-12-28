"""far_mesh.py [level ...]: far levels, their shadow meshes and the far clubs from the frozen near model -> work/claude/lod/<level>.npz (mm, y up, front +z).
Faces that no pose shows are left out (they would come through the coarse clothes); small things (rivets, studs, laces ...) become paint. The rest is collapsed as one mesh onto old corners (far_qem.c), the error
measured over poses of all clips, so every corner keeps its weights; then the visible levels are fitted to the near surface of the same part."""
import sys, ctypes, subprocess, json, os
from pathlib import Path
import numpy as np
from collections import Counter
from scipy.sparse import coo_matrix, vstack
from scipy.sparse.linalg import lsqr
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; P = H.parents[2]; sys.path[:0] = [str(H), str(P / 'scripts')]
import importlib.util
sp_ = importlib.util.spec_from_file_location('raster', H / 'fast.py'); fast = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(fast)      # fast.so lies beside it, so no plain import
from fk import G
W = P / 'work/claude'; LD = W / 'lod'; LD.mkdir(exist_ok=True)
def lib(name, *flags):
    so, src = LD / (name + '.so'), H / (name + '.c')
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC', *flags, '-o', str(so), str(src), '-lm'], check=True)
    return ctypes.CDLL(str(so))
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
R_ = np.load(P / 'work/tex/frozen/rig.npz', allow_pickle=True); V = R_['v'] @ C.T * 1000; T = R_['f'].astype(int); SK = R_['w'].astype(float); NM = [str(x) for x in R_['names']]; PART = np.array([str(x) for x in R_['mats']])[R_['mat']].astype('U12'); GLBF = Path(os.environ.get('CLIPS_GLB', str(P / 'export/mm7_7m452.glb')))
for q_ in ('Fleece', 'Boot', 'Sole', 'Cuff', 'Stud'):
    for s_ in 'LR': PART[PART == q_ + s_] = f'{q_}.{s_}'
_m = V[T].mean(1); PART[(PART == 'Skin') & (_m[:, 1] > 1462 + .30 * (60 - _m[:, 2])) & (abs(_m[:, 0]) < 115)] = 'Face'      # skin of the head, of the hands and the rest: one surface, own shares of the triangles
for s_ in 'LR': h_ = [i for i, n in enumerate(NM) if n.startswith(f'B_{s_}_') and ('Hand' in n or 'Finger' in n)]; PART[(PART == 'Skin') & (SK[T][:, :, h_].sum(2).mean(1) > .5)] = 'Hand.' + s_
ONE = lambda p: 'Skin' if p in ('Skin', 'Face', 'Hand.L', 'Hand.R') else p
POSES = dict(Standing=[0], Walking=[0, .27, .55, .82], Jog=[0, .17, .35, .53], Attack=[.27, .47, .73, .8, .97, 1.2], Hit=[.2, .4], Fidget=[1.3, 2.6], Death=[.3, .5, .73, 1.], Dead=[0])
def keys():
    g = G('', GLBF); k = g.j['skins'][0]; jn = [g.n[i]['name'] for i in k['joints']]; assert jn == NM; ib = g.acc(k['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); out = []; fall = []
    for c, ts in POSES.items():
        t, w = g.world(c); M = np.stack([w[n] for n in jn], 1) @ ib
        for s in ts: i = int(np.argmin(abs(t - s))); out.append((M[i][:, :3, :3], M[i][:, :3, 3] * 1000))
        if c in ('Death', 'Dead', 'Attack', 'Walking', 'Jog', 'Hit'): fall += [(m[:, :3, :3], m[:, :3, 3] * 1000) for m in M]
    return out, fall
KEYS, FALL = keys()
pose = lambda v, w, k: np.einsum('vj,jab,vb->va', w, k[0], v) + w @ k[1]
def seen():
    """share of free directions per face, best pose"""
    RAY = lib('far_ray', '-fopenmp'); RAY.tree.restype = ctypes.c_void_p; rng = np.random.default_rng(1); best = np.zeros(len(T)); d = rng.normal(size=(48, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; b = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float); b /= b.sum(1)[:, None]
    for k in KEYS:
        X = pose(V, SK, k); t = np.ascontiguousarray(X[T].reshape(-1, 9), 'f4'); tree = ctypes.c_void_p(RAY.tree(len(T), ptr(t))); n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; cnt = np.zeros(len(T))
        for q in b:
            c = np.einsum('k,fkc->fc', q, X[T]) + n * .4; f, j = np.nonzero(n @ d.T > .12); o = np.ascontiguousarray(c[f], 'f4'); D = np.ascontiguousarray(d[j], 'f4'); h = np.empty(len(f), 'i4'); z = np.zeros((len(f), 3), 'f4'); tm = np.full(len(f), 4000., 'f4'); RAY.cast(tree, len(f), ptr(o), ptr(D), ptr(tm), 0, ptr(h), ptr(z)); np.add.at(cnt, f, h < 0)
        RAY.drop(tree); best = np.maximum(best, cnt / (len(b) * 24.))
    return best
so = LD / 'seen.npy'
if not so.exists() or so.stat().st_mtime < (GLBF).stat().st_mtime: np.save(so, seen())
SEEN = np.load(so); assert len(SEEN) == len(T)
side = lambda q: [q + '.L', q + '.R']
from scipy.spatial import ConvexHull
for s_ in 'LR':                                                 # fingers cannot be collapsed far: the last levels wear a closed mitten, the hull of the hand as it hangs in Standing, on the hand bone alone
    u_ = np.unique(T[PART == 'Hand.' + s_]); b_ = NM.index(f'B_{s_}_Hand'); X_ = pose(V[u_], SK[u_], KEYS[0]); X_ = (X_ - KEYS[0][1][b_]) @ np.linalg.inv(KEYS[0][0][b_]).T; h_ = ConvexHull(X_); m_ = X_.mean(0); g_ = h_.simplices.copy(); nn_ = np.cross(X_[g_[:, 1]] - X_[g_[:, 0]], X_[g_[:, 2]] - X_[g_[:, 0]]); fl_ = (nn_ * (X_[g_].mean(1) - m_)).sum(1) < 0; g_[fl_] = g_[fl_][:, ::-1]; w_ = np.zeros((len(u_), len(NM))); w_[:, b_] = 1
    T = np.vstack([T, g_ + len(V)]); V = np.vstack([V, X_]); SK = np.vstack([SK, w_]); PART = np.r_[PART.astype('U12'), np.full(len(g_), 'Mitt.' + s_)]; SEEN = np.r_[SEEN, np.ones(len(g_))]
OVER = {**{f'Stud.{s}': [f'Cuff.{s}'] for s in 'LR'}, 'Buckle': ['Belt'], 'Eye': ['Face'], 'Ring': ['Lock'], 'Root': ['Face'], **{f'Sole.{s}': [f'Boot.{s}'] for s in 'LR'}, **{f'Hand.{s}': [f'Mitt.{s}'] for s in 'LR'}}
SMALL = side('Stud')
SPEC = dict(
 lod1=dict(goal=3430, drop=[], cap=4., see=.004, head=3.2, hand=2.2),
 lod2=dict(goal=1335, drop=SMALL + ['Buckle', 'Lining', *side('Sole')], cap=9., see=.01, head=3., hand=2.),
 lod3=dict(goal=672, drop=SMALL + ['Buckle', 'Root', 'Lining', *side('Sole'), *side('Hand')], cap=11., see=.02, head=2.6, hand=1.6),
 shadow0=dict(goal=1190, see=.01, head=1.5, hand=1.6), shadow1=dict(goal=990, see=.015, head=1.5, hand=1.6), shadow2=dict(goal=590, see=.03, head=1.5, hand=1.4), shadow3=dict(goal=345, see=.04, head=1.4, hand=1.2))
for k in ('shadow0', 'shadow1', 'shadow2', 'shadow3'): SPEC[k].update(drop=SMALL + ['Buckle', 'Eye', *side('Sole')], cap=0)
for k in SPEC: SPEC[k]['drop'] = SPEC[k]['drop'] + side('Hand' if k in ('shadow2', 'shadow3') else 'Mitt') if k != 'lod3' else SPEC[k]['drop']
if os.environ.get('SPEC'): [SPEC[k].update(x) for k, x in json.loads(os.environ['SPEC']).items()]
def weld(F):
    """corners at one place with the same weights are one"""
    use, inv = np.unique(F, return_inverse=True); key = np.c_[np.round(V[use], 2), np.round(SK[use], 2)]; _, first, to = np.unique(key, axis=0, return_index=True, return_inverse=True); return use[first], to.reshape(-1)[inv.reshape(F.shape)]
def comps(f, n):
    from scipy.sparse.csgraph import connected_components
    return connected_components(coo_matrix((np.ones(f.size), (f.ravel(), np.roll(f, 1, 1).ravel())), shape=(n, n)), directed=False)[1][f[:, 0]]
def qem(X, f, goal, fw, w):
    f = f.astype('i4').copy(order='C'); out = np.ones(len(f), 'u1'); err = ctypes.c_double(); X = np.ascontiguousarray(X, 'f8'); lib('far_qem').qem(X.shape[1], len(f), len(X), ptr(X), ptr(f), ptr(np.ascontiguousarray(fw, 'f8')), ptr(np.zeros(X.shape[1], 'u1')), ptr(np.ascontiguousarray(w, 'f8')), int(goal), ctypes.byref(err), ptr(out)); return f, out > 0, err.value
def fit(q, f, part, near_v, cap, group, rounds=3):
    """corners move so that the coarse surface lies on the near one of the same part"""
    q0 = q.copy(); mv = np.zeros_like(q); cnt = np.zeros(len(q))
    for p in np.unique(part):
        m = np.flatnonzero(part == p); u, g = np.unique(f[m], return_inverse=True); g = g.reshape(-1, 3); x = q0[u].copy(); s = near_v[T[group(p)]]; fnn = np.cross(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0]); ar = np.linalg.norm(fnn, axis=1); rng = np.random.default_rng(1); n = max(1500, len(m) * 50); pk = rng.choice(len(s), n, p=ar / ar.sum()); b = rng.dirichlet((1, 1, 1), n); S = np.einsum('ij,ijk->ik', b, s[pk]); SN = fnn[pk] / ar[pk][:, None]
        for _ in range(rounds):
            d, h = fast.nearest(S * .001, x * .001, g, .05); ok = h >= 0; t = x[g[h]]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-9; ok &= (fn * SN).sum(1) > .3; r = ((S - t[:, 0]) * fn).sum(1); ok &= abs(r) < 25; k = np.flatnonzero(ok)
            if len(k) < 20: break
            t, nn = t[k], fn[k]; pr = S[k] - r[k, None] * nn; a_, b_, c_ = t.transpose(1, 0, 2); A2 = np.einsum('ij,ij->i', np.cross(b_ - a_, c_ - a_), nn); bu = np.einsum('ij,ij->i', np.cross(c_ - b_, pr - b_), nn) / A2; bv = np.einsum('ij,ij->i', np.cross(a_ - c_, pr - c_), nn) / A2; bc = np.clip(np.c_[bu, bv, 1 - bu - bv], 0, 1); bc /= bc.sum(1)[:, None]
            rows = np.repeat(np.arange(len(k)), 9); cols = (g[h[k]][:, :, None] * 3 + np.arange(3)).reshape(-1); B = coo_matrix(((bc[:, :, None] * nn[:, None, :]).reshape(-1), (rows, cols)), shape=(len(k), 3 * len(x))); reg = np.full(3 * len(x), np.sqrt(len(k) / len(x)) * .35); x = x + lsqr(vstack([B, coo_matrix((reg, (np.arange(3 * len(x)),) * 2))]).tocsr(), np.r_[r[k], reg * (q0[u] - x).ravel() * .3], iter_lim=400)[0].reshape(-1, 3); m_ = np.linalg.norm(x - q0[u], axis=1); x = q0[u] + (x - q0[u]) * np.minimum(1, cap / np.maximum(m_, 1e-6))[:, None]
        mv[u] += x - q0[u]; cnt[u] += 1
    return q0 + mv / np.maximum(cnt, 1)[:, None]
def lift(q, w, least=.6):
    """no corner under the floor in any frame: raised in that pose, the change goes back into the rest pose"""
    q = q.copy(); most = 0
    for _ in range(5):
        for R, p in FALL:
            B = np.einsum('vj,jab->vab', w, R); y = np.einsum('vb,vb->v', B[:, 1], q) + w @ p[:, 1]; k = np.flatnonzero(y < least)
            if len(k): most = max(most, least - y[k].min()); q[k] += np.linalg.solve(B[k], np.c_[0 * k, least - y[k], 0 * k][:, :, None])[:, :, 0] * .9
    return q, most
def normals(q, f, part, hard=62.):
    """per face corner: smooth inside a part, broken at edges sharper than `hard`"""
    a, b, c = q[f].transpose(1, 0, 2); n = np.cross(b - a, c - a); fn = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12); at = [[] for _ in q]; ang = np.zeros((len(f), 3))
    for k in range(3):
        x, y, z = q[f[:, k]], q[f[:, (k + 1) % 3]], q[f[:, (k + 2) % 3]]; u, w = y - x, z - x; ang[:, k] = np.arccos(np.clip((u * w).sum(1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(w, axis=1) + 1e-12), -1, 1)); [at[v].append((i, k)) for i, v in enumerate(f[:, k])]
    N = np.zeros((len(f), 3, 3)); ch = np.cos(np.radians(hard))
    for i in range(len(f)):
        for k in range(3): s = sum(fn[j] * ang[j, l] for j, l in at[f[i, k]] if part[j] == part[i] and fn[j] @ fn[i] > ch); N[i, k] = s / (np.linalg.norm(s) + 1e-12)
    return N
def level(name):
    s = SPEC[name]; drop = s['drop']; k = (SEEN > s['see']) & ~np.isin(PART, drop); mid = V[T].mean(1)
    for p in np.unique(PART[k]):                                # the clothes overlap out of sight: a margin of it stays, else gaps open when the rims get coarse
        a, b = np.flatnonzero(k & (PART == p)), np.flatnonzero(~k & (PART == p))
        if len(b): k[b[cKDTree(V[T[a]].reshape(-1, 3)).query(V[T[b]].reshape(-1, 3))[0].reshape(-1, 3).min(1) < 25]] = True
    ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); F0 = np.flatnonzero(k); ids, f = weld(T[F0]); VV = V[ids].copy(); ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0]); F0, f = F0[ok], f[ok]
    if 'Sole.L' in drop: j = np.unique(f[np.isin(PART[F0], side('Boot'))]); j = j[VV[j, 1] < 40]; VV[j, 1] -= 9.5 * (40 - VV[j, 1]) / 30      # his boots are closed below: they go down to the floor, the sole is paint
    c = comps(f, len(ids)); A_ = np.bincount(c, ar[F0]); big = np.isin(c, np.flatnonzero(A_ > {'1': 300, '2': 1200, '3': 2500}.get(name[-1], 600))); F0, f = F0[big], f[big]; use, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); ids = ids[use]; VV = VV[use]      # crumbs go
    X = np.stack([VV] + [pose(VV, SK[ids], q) for q in KEYS]); pt = PART[F0]; m = VV[f].mean(1); fw = np.ones(len(f)); far = name[-1]; fw[np.isin(pt, ['Face', 'Eye'])] = s['head']; fw[(pt == 'Face') & (m[:, 2] < 10) & (abs(m[:, 0]) < 60)] = 1.2; fw[np.isin(pt, side('Hand') + side('Mitt'))] = s['hand']; fw[np.isin(pt, ['Lining', *side('Sole')])] = .5; fw[np.isin(pt, ['Lock', 'Root'])] = 1.8 if name in ('lod1', 'lod2') else .7; fw[np.isin(pt, ['Hem', *side('Fleece')])] = .7; fw[pt == 'Doublet'] = {'2': 1., '3': 1.3}.get(far, .8); fw[pt == 'Skirt'] = {'2': 4., '3': 6.}.get(far, 1.); fw[pt == 'Hem'] = {'2': 1.6, '3': 2.}.get(far, .7); fw[np.isin(pt, ['Belt', *side('Cuff'), *side('Boot')])] = {'2': 1.5, '3': 2.}.get(far, 1.); fw[np.isin(pt, side('Stud'))] = .6; fw *= np.clip(SEEN[F0] * 6, .15, 1)
    g, al, err = qem(X, f, s['goal'], fw, np.r_[8., np.ones(len(KEYS))]); f, F0 = g[al], F0[al]; part = PART[F0]; have = set(part); own = {p: [p] + [o for o, t in OVER.items() if p in t and o not in have] + (['Skin', 'Face', 'Hand.L', 'Hand.R'] if p in ('Skin', 'Face', 'Hand.L', 'Hand.R') else []) for p in have}; q = VV.copy()
    if s['cap']: q = fit(q, f, part, V, s['cap'], lambda p: np.isin(PART, own[p]) & (SEEN > .004) if 'Mitt' not in p else PART == p)
    if name in ('lod2', 'lod3'):                                # skin of the trunk under the tunic lies at least 10 mm below it, or coarse triangles come through the back
        j = np.unique(f[part == 'Skin']); j = j[SK[ids[j]][:, [i for i, n in enumerate(NM) if 'Spine' in n or 'Clavicle' in n or n == 'B_Pelvis']].sum(1) > .5]; D_ = V[T[PART == 'Doublet']]; d, h = fast.nearest(q[j] * .001, D_.reshape(-1, 3) * .001, np.arange(len(D_) * 3).reshape(-1, 3), .06); t = D_[np.maximum(h, 0)]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; sd = ((q[j] - t[:, 0]) * nn).sum(1); top = np.where(nn[:, 2] < 0, D_[D_[:, :, 2].mean(1) < 0][:, :, 1].max(), D_[D_[:, :, 2].mean(1) > 0][:, :, 1].max()); k_ = (h >= 0) & (q[j][:, 1] < top - 12) & (sd > -10) & (sd < 25); q[j[k_]] += nn[k_] * (-10 - sd[k_])[:, None]; print(name, 'skin put under the tunic', int(k_.sum()))
    use, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); q, w = q[use], SK[ids][use]; q, up = lift(q, w); area = np.linalg.norm(np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]), axis=1); f, part, F0 = f[area > .5], part[area > .5], F0[area > .5]
    np.savez(LD / (name + '.npz'), v=q, f=f, w=w, n=normals(q, f, np.array([ONE(p) for p in part])), part=part, near=F0); print('LEVEL', name, len(f), 'corners', len(q), 'raised %.1f mm' % up, 'error %.3g' % err, dict(Counter(part.tolist())), flush=True)
def clubs():
    c = np.load(P / 'work/tex/frozen/geo_Bill.npz'); v = c['v'] * 1000; tg = np.array([str(x) for x in c['tag']]); u, i = np.unique(np.round(v, 2), axis=0, return_inverse=True); f0 = i.reshape(-1)[c['f'].astype(int)]; ok = (f0[:, 0] != f0[:, 1]) & (f0[:, 1] != f0[:, 2]) & (f0[:, 2] != f0[:, 0]); f0, tg = f0[ok], tg[ok]; fw = np.select([tg == 'Blade', tg == 'Iron'], [12., .12], 1.)
    for l, goal in ((1, 281), (2, 140), (3, 67)): g, al, e = qem(u[None], f0, goal, fw, [1.]); al2 = al.copy(); tt = tg[al2]; use, f = np.unique(g[al2], return_inverse=True); f = f.reshape(-1, 3); q = u[use]; np.savez(LD / f'club{l}.npz', v=q, f=f, n=normals(q, f, tt, 50.), part=tt); print('BILL', l, len(f), dict(Counter(tt.tolist())), 'box', q.min(0).round().tolist(), q.max(0).round().tolist(), 'near', u.min(0).round().tolist(), u.max(0).round().tolist())
if __name__ == '__main__':
    print('hidden', (SEEN == 0).sum(), 'little', ((SEEN > 0) & (SEEN < .01)).sum()); [level(n) for n in (sys.argv[1:] or SPEC) if n != 'club']; clubs()
