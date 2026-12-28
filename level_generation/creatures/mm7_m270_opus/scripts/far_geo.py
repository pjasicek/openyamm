"""far_geo.py [1 2 3 s0 s1 s2 s3 w1 w2 w3]: far levels of the staff lich, shadow copies and staff -> work/reduce/geo_<level>.npz (partuv_venv: igl). Every part of LOD0 is a regular grid, so a far part is the same grid with fewer columns and rows: each new
point is a weighted mean of LOD0's points round it (place AND bone weights), so it moves as LOD0 does; closed rings get LOD0's mean width back, open ends stay in place. Skull, jaw and shoes are collapsed with quadrics. The far materials are
two-sided: linings are only kept where one looks into black (cuffs, armholes, coif, throat). v, f, n corner normals; src where LOD0's paint is read; grp the LOD0 parts it may come from; w weights; lab part names."""
import sys, json
from pathlib import Path
import numpy as np, igl
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); G = dict(np.load(P / 'work/rig.npz', allow_pickle=True)); PN = [str(x) for x in G['parts']]; NM = [str(x) for x in G['names']]; V, W, F, part = G['v'], G['w'], G['f'], G['part']; fp = part[F[:, 0]]
FN0 = np.zeros((len(F), 3, 3))
for g in ('Body', 'Head'): z = np.load(P / f'work/frozen/geo_{g}.npz', allow_pickle=True); FN0[z['fid']] = np.where((z['f'] == F[z['fid']]).all(1)[:, None, None], z['n'], z['n']); assert (z['f'] == F[z['fid']]).all()
I = lambda n: np.nonzero(part == PN.index(n))[0]
def ids(*pats): return [i for i, n in enumerate(PN) if any(n == p or (p.endswith('*') and n.startswith(p[:-1])) for p in pats)]
class Level:
    def __init__(s): s.v, s.f, s.n, s.src, s.grp, s.w, s.o, s.lab = [], [], [], [], [], [], 0, []
    def add(s, name, v, f, w, grp, n=None, src=None, out=None):
        """out: a point inside the part (or one per face): faces turn away from it; n: corner normals, else smooth from the faces"""
        v, f = np.asarray(v, float), np.asarray(f, int); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 2e-9; f, fn = f[ok], fn[ok]; n = n[ok] if n is not None else None
        if out is not None: fl = (fn * (v[f].mean(1) - (out[ok] if np.ndim(out) == 2 else out))).sum(1) < 0; f = np.where(fl[:, None], f[:, ::-1], f); fn = np.where(fl[:, None], -fn, fn)
        if n is None: vn = np.zeros_like(v); key = np.unique(v.round(5), axis=0, return_inverse=True)[1].reshape(-1); vk = np.zeros((key.max() + 1, 3)); [np.add.at(vk, key[f[:, k]], fn) for k in range(3)]; n = un(vk[key])[f]
        d = np.einsum('fkc,fc->fk', n, un(fn)); n = np.where((d < .15)[..., None], un(n + un(fn)[:, None] * (.35 - d)[..., None]), n); s.v.append(v); s.f.append(f + s.o); s.o += len(v); s.n.append(n); s.src.append(v if src is None else np.asarray(src, float)); g = np.full((len(f), 40), -1); g[:, :len(grp)] = grp; s.grp.append(g); s.w.append(w / w.sum(1, keepdims=True)); s.lab += [name] * len(f)
    def save(s, f):
        g = np.vstack(s.grp); lab = np.array(s.lab); F_ = np.vstack(s.f); np.savez(f, v=np.vstack(s.v), f=F_, n=np.vstack(s.n), src=np.vstack(s.src), grp=g[:, :max(1, (g >= 0).sum(1).max())], w=np.vstack(s.w), lab=lab); c = {}
        for l, k in zip(*np.unique([x.split('.')[0] for x in lab], return_counts=True)): c[str(l)] = int(k)
        print(f.stem, len(F_), 'triangles', c, flush=True)
def rows(n, m, closed=False, soft=1., at=None):
    """m x n matrix: which old rows make which new row. closed: round a ring; else both ends stay exactly. soft: half width of the mean in new steps (0 = take the row itself); at: chosen places instead of even ones"""
    x = np.arange(m) * n / m if closed else np.linspace(0, n - 1, m) if at is None else np.asarray(at, float); m = len(x); h = max(soft * (n / m if closed else (n - 1) / max(m - 1, 1)) * .5, .5); A = np.zeros((m, n)); i = np.arange(n)
    for r, c in enumerate(x):
        d = np.abs(i - c); d = np.minimum(d, n - d) if closed else d; hh = h if closed else min(h, max(min(c, n - 1 - c), 0) + 1e-9) if min(c, n - 1 - c) < .01 else h; a = np.clip(hh + .5 - d, 0, 1)
        if a.sum() < 1e-6 or soft == 0 or (not closed and min(c, n - 1 - c) < .01): a = np.zeros(n); j = int(np.floor(c + 1e-9)); t = c - j; a[j % n] += 1 - t; a[(j + 1) % n if closed else min(j + 1, n - 1)] += t
        A[r] = a / a.sum()
    return A
def quads(a, b, ca, cb):
    q = [(i * b + j, i * b + (j + 1) % b, ((i + 1) % a) * b + (j + 1) % b, ((i + 1) % a) * b + j) for i in range(a if ca else a - 1) for j in range(b if cb else b - 1)]; return np.array(q)
def tri(q, v):
    d = np.linalg.norm(v[q[:, 0]] - v[q[:, 2]], axis=1) <= np.linalg.norm(v[q[:, 1]] - v[q[:, 3]], axis=1); return np.vstack([np.where(d[:, None], q[:, [0, 1, 2]], q[:, [0, 1, 3]]), np.where(d[:, None], q[:, [0, 2, 3]], q[:, [1, 2, 3]])])
def grid(L, name, n, k, m, r, ca=False, cb=False, idx=None, keep=(), at=None, rat=None, soft=1., full=False, out=0., grp=None, lab=None, turn=False, shrink=1.):
    """part name as grid of n columns x k rows -> m x r. ca/cb: closed across columns/rows; keep: joints' name (unused rows); full: closed columns get LOD0's mean width; out: metres outwards"""
    i = (I(name) if idx is None else idx).reshape(n, k); A, B = rows(n, m, ca, soft, at), rows(k, r, cb, soft if rat is None else 0, rat); m, r = len(A), len(B); X = np.einsum('ac,cbx,db->adx', A, V[i], B); w = np.einsum('ac,cbx,db->adx', A, W[i], B)
    if full:          # mean way round and the cross size as in LOD0, row by row
        O_ = np.einsum('cbx,db->cdx', V[i], B); c0, c1 = O_.mean(0), X.mean(0); s0, s1 = O_ - c0, X - c1; f = np.linalg.norm(s0, axis=2).mean(0) / np.linalg.norm(s1, axis=2).mean(0); X = c1 + s1 * f[None, :, None] + 0; cor = np.ptp(O_, axis=0) / np.maximum(np.ptp(X, axis=0), 1e-6); X = X.mean(0) + (X - X.mean(0)) * np.clip(cor, .97, 1.06)
    X = X.mean(0) + (X - X.mean(0)) * shrink; v, ww = X.reshape(-1, 3), w.reshape(-1, W.shape[1]); f = tri(quads(m, r, ca, cb), v); g = [PN.index(name)]
    # LOD0's side is the outside: compare with the nearest LOD0 face of the part
    fm = np.isin(F, i).all(1); T_ = V[F[fm]]; nn = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); y = v[f]; j = cKDTree(T_.mean(1)).query(y.mean(1), k=3)[1]; nv = un(nn[j].sum(1)); fn = np.cross(y[:, 1] - y[:, 0], y[:, 2] - y[:, 0]); f = np.where(((fn * nv).sum(1) * (-1 if turn else 1) < 0)[:, None], f[:, ::-1], f)          # turn: a lining, it faces inwards
    src = v.copy()
    if out: vn = np.zeros_like(v); y = v[f]; fn = np.cross(y[:, 1] - y[:, 0], y[:, 2] - y[:, 0]); [np.add.at(vn, f[:, q], fn) for q in range(3)]; v = v + un(vn) * (-out if turn else out)
    L.add(lab or name, v, f, ww, ids(*grp) if grp else g, src=src); return v
def big(X, O_):
    """closed rings shrink when points are averaged: each line of the ring X (m, k, 3) gets the mean width of O_ (n, k, 3) back"""
    c0, c1 = O_.mean(0), X.mean(0); f = np.linalg.norm(O_ - c0, axis=2).mean(0) / np.linalg.norm(X - c1, axis=2).mean(0); return c0 + (X - c1) * f[None, :, None]
def pipe(L, name, n, m, mode, closed=False, grp=None):
    """the gold borders: half pipes of 5 points across (0 and 4 lie on the plate, 2 is the ridge). mode 3: ridge and both edges; 2: one flat band as wide as the pipe, at .55 of its height. The paint is read from the lit upper part of the pipe, not from its dark feet"""
    i = I(name)[:n * 5].reshape(n, 5); A = rows(n, m, closed, 1.); X = np.einsum('ac,cbx->abx', A, V[i]); X = big(X, V[i]) if closed else X; w = np.einsum('ac,cbx->abx', A, W[i])
    if mode == 3: Y = X[:, [0, 2, 4]].copy(); Y[:, 0] += (X[:, 1] - X[:, 0]) * .25; Y[:, 2] += (X[:, 3] - X[:, 4]) * .25; w = w[:, [0, 2, 4]]; S = np.stack([X[:, 1] * .7 + X[:, 0] * .3, X[:, 2], X[:, 3] * .7 + X[:, 4] * .3], 1)
    else: mid = (X[:, 0] + X[:, 4]) / 2; Y = np.stack([X[:, 0], X[:, 4]], 1) + ((X[:, 2] - mid) * .55)[:, None]; w = w[:, [0, 4]]; S = np.stack([X[:, 1], X[:, 3]], 1)
    r = Y.shape[1]; v = Y.reshape(-1, 3); f = tri(quads(m, r, closed, False), v); hump = np.repeat(X.mean(1)[:, None] - (X[:, 2] - (X[:, 0] + X[:, 4]) / 2)[:, None] * 2, r, 1).reshape(-1, 3); L.add(name, v, f, w.reshape(-1, W.shape[1]), ids(name, *(grp or ())), src=S.reshape(-1, 3), out=hump[f].mean(1))
def ring4(L, name, n, m, mode, far, k=4):
    """closed gold rings of 4 points across (elbow, wrist). far: the part's other end, the point of the ring towards it lies on the plate and is left out; mode 3: the other three, 2: a flat band between the outer and the inner one"""
    i = I(name).reshape(n, k); A = rows(n, m, True, 1.); X = big(np.einsum('ac,cbx->abx', A, V[i]), V[i]); w = np.einsum('ac,cbx->abx', A, W[i]); c = V[i].mean((0, 1)); a = int(((V[i].mean(0) - c) @ un(far - c)).argmax()); pick = [(a + 1) % 4, (a + 2) % 4, (a + 3) % 4] if mode == 3 else [(a + 1) % 4, (a + 3) % 4]; Y = X[:, pick]; S = Y.copy()
    if mode == 2: Y = Y + ((X[:, (a + 2) % 4] - Y.mean(1)) * .6)[:, None]
    r = len(pick); v = Y.reshape(-1, 3); f = tri(quads(m, r, True, False), v); L.add(name, v, f, w[:, pick].reshape(-1, W.shape[1]), ids(name), src=S.reshape(-1, 3), out=np.repeat(X[:, a][:, None], r, 1).reshape(-1, 3)[f].mean(1))
def whole(X):
    """triangle corners -> points and faces that qslim takes: corners at one place are one point, but only across edges that join exactly two faces of the same turn (so the mesh is cut open where it is not a proper surface)"""
    U, g = np.unique(X.reshape(-1, 3).round(6), axis=0, return_inverse=True); g = g.reshape(-1, 3); ok = (g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2]); g = g[ok]; _, i = np.unique(np.sort(g, 1), axis=0, return_index=True); g = g[np.sort(i)]; e = {}; n = len(g); root = np.arange(3 * n)
    def top(a):
        while root[a] != a: root[a] = root[root[a]]; a = root[a]
        return a
    for t in range(n):
        for k in range(3): a, b = g[t, k], g[t, (k + 1) % 3]; e.setdefault((min(a, b), max(a, b)), []).append((a < b, 3 * t + k, 3 * t + (k + 1) % 3))
    for q in e.values():
        if len(q) == 2 and q[0][0] != q[1][0]: root[top(q[0][1])] = top(q[1][2]); root[top(q[0][2])] = top(q[1][1])
    r = np.array([top(a) for a in range(3 * n)]); u, h = np.unique(r, return_inverse=True); return U[g.ravel()[u]], h.reshape(-1, 3)
def slim(L, pats, m, size=True, lab=None, grp=None):
    """quadrics on the parts together (weights of the nearest LOD0 point), then width, depth and height as before"""
    p_ = ids(*pats.split()); fm = np.isin(fp, p_); i, g = np.unique(F[fm], return_inverse=True); g = g.reshape(-1, 3); U = V[i]
    if m < len(g):
        U_, g_ = whole(V[F[fm]]); r = igl.qslim(np.asfortranarray(U_), np.asfortranarray(g_.astype(np.int32)), m, False); assert len(r[1]), 'qslim refuses ' + pats; Y, H = np.array(r[0]), np.array(r[1]); j = np.unique(H); H = np.searchsorted(j, H); Y = Y[j]
        if size: a, b = U.min(0), U.max(0); c, d = Y.min(0), Y.max(0); Y = (Y - (c + d) / 2) * np.clip((b - a) / np.maximum(d - c, 1e-6), .95, 1.08) + (a + b) / 2
    else: Y, H = U, g
    wi = W[i[cKDTree(U).query(Y, k=3)[1]]].mean(1); T_ = V[F[fm]]; n0 = FN0[fm]; fn0 = un(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); fn = un(np.cross(Y[H[:, 1]] - Y[H[:, 0]], Y[H[:, 2]] - Y[H[:, 0]])); N = np.zeros((len(H), 3, 3)); s = T_ * .7 + T_.mean(1)[:, None] * .3
    for a in range(len(H)):
        ok = fn0 @ fn[a] > .3
        for k in range(3): d = np.linalg.norm(s - Y[H[a, k]], axis=2) + 9 * ~ok[:, None]; q = np.unravel_index(d.argmin(), d.shape); N[a, k] = n0[q] if ok[q[0]] else fn[a]
    L.add(lab or pats.split()[0], Y, H, wi, ids(*(grp or pats).split()), n=N)
def bar(L, pats, secs, k, lab, grow=1., cap=True, turn=0.):
    """a bone chain as one bar: parts one after the other (their points ordered along the bone); secs: [(part index, share along it)..] sections; k sides, LOD0's mean width there"""
    names = pats.split(); R_, w_ = [], []; ax_ = []
    for p, t in secs:
        i = I(names[p]); X = V[i]; c = X.mean(0); d = np.linalg.svd(X - c, full_matrices=False)[2][0]; ref = V[I(names[min(p + 1, len(names) - 1)])].mean(0) - V[I(names[max(p - 1, 0)])].mean(0) if len(names) > 1 else d; d = d if d @ ref >= 0 else -d; h = (X - c) @ d; lo, hi = h.min(), h.max(); x = lo + (hi - lo) * t; m = np.abs(h - np.clip(x, lo + (hi - lo) * .12, hi - (hi - lo) * .12)) < (hi - lo) * .17; Q = X[m] if m.sum() > 3 else X; cen = Q.mean(0); cen = cen + d * (x - (cen - c) @ d); r = np.linalg.norm((Q - Q.mean(0)) - np.outer((Q - Q.mean(0)) @ d, d), axis=1).mean(); R_.append((cen, d, r)); w_.append(W[i][m].mean(0) if m.sum() else W[i].mean(0))
    up = np.array([.13, .97, .2]); rings_ = []
    for c, d, r in R_: e1 = un(up - (up @ d) * d); e2 = np.cross(d, e1); a = 2 * np.pi * np.arange(k) / k + turn; rings_.append(c + r * grow * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2) * (1.21 if k == 3 else 1.11 if k == 4 else 1.05))
    v = np.array(rings_).reshape(-1, 3); m = len(R_); f = tri(quads(m, k, False, True), v); mid = np.array([c for c, _, _ in R_]); o = np.concatenate([(mid[:-1] + mid[1:]).repeat(k, 0) / 2] * 2)
    if cap: e = [((m - 1) * k, (m - 1) * k + j, (m - 1) * k + j + 1) for j in range(1, k - 1)]; f = np.vstack([f, e]); o = np.vstack([o, np.repeat(R_[-1][0][None] - R_[-1][1] * .01, len(e), 0)])
    L.add(lab, v, f, np.repeat(np.array(w_), k, 0), ids(*names), out=o)
def fan(L, name, idx, lab, grp):
    """a flat dark lid through the points idx"""
    f = np.array([(0, a, a + 1) for a in range(1, len(idx) - 1)]); L.add(lab, V[idx], f, W[idx], ids(*grp.split()), out=V[idx].mean(0) - [0, 0, 1])
def hands(L, segs, k, palm):
    for S in 'LR':
        slim(L, f'Hand.carpus.{S}', palm)
        for f in range(1, 6): n = 3 if f == 1 else 4; bar(L, ' '.join(f'Hand.f{f}{q}.{S}' for q in range(n)), [(min(int(x), n - 1), x - min(int(x), n - 1)) for x in (np.array(segs) * n)], k, f'Hand.f{f}.{S}')
def prongs(L, m, name='Crown.prong'):
    """each spike of the crown on its own"""
    i, g = np.unique(F[fp == PN.index(name)], return_inverse=True); g = g.reshape(-1, 3); from_ = V[i]; a = np.degrees(np.arctan2(from_[:, 0], -from_[:, 1])); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; key = np.unique(from_.round(5), axis=0, return_inverse=True)[1].reshape(-1); e = np.vstack([key[g[:, :2]], key[g[:, 1:]]]); lb = cc(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (key.max() + 1,) * 2), False)[1][key[g[:, 0]]]; hd = np.eye(len(NM))[NM.index('B_Head')]; gr = ids(name, 'Pearl', 'Crown.band')
    cen = {q: from_[g[lb == q]].reshape(-1, 3).mean(0) for q in np.unique(lb)}; ang = {q: np.degrees(np.arctan2(c[0], -c[1])) for q, c in cen.items()}; return lb, g, from_, cen, ang, hd, gr
if __name__ == '__main__':
    import far_spec
    for lv in sys.argv[1:] or ('1', '2', '3', 's0', 's1', 's2', 's3', 'w1', 'w2', 'w3'): L = Level(); far_spec.build(lv, L); L.save(O / f'geo_{lv}.npz')
