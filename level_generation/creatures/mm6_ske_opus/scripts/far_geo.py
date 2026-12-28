"""far_geo.py [levels 1 2 3 s0 s1 s2 s3 w1 w2 w3]: the far levels of body (1..3), shadow copies (s0..s3) and cutlass (w1..w3), laid along LOD0's bones -> work/reduce/geo_<level>.npz. Runs in partuv_venv (igl).
A shaft becomes a closed bar with three to five sides through a few chosen sections of LOD0; each section keeps LOD0's mean width and its flat or round shape, so nothing gets thinner. Ribs of the far levels are
rows of bars between the ten real ones, wider by the same factor as they are fewer: the share of sky between them stays. Skull, jaw, hip, blades and knuckled ends are collapsed one by one (quadrics), never together.
v, f corners; n corner normals; src where on LOD0 the texture is read; grp the LOD0 parts it may be read from; w weights."""
import sys, json
from pathlib import Path
import numpy as np, igl
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, cKDTree
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; O.mkdir(exist_ok=True); un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
Q = dict(np.load(P / 'work/frozen/body.npz')); PN = [str(x) for x in Q['parts']]; fp = Q['part'][Q['f'][:, 0]]; SPEC = json.loads((P / 'scripts/far.json').read_text())
FN0 = np.zeros((len(Q['f']), 3, 3))
for g in ('Body', 'Head'): z = np.load(P / f'work/frozen/geo_{g}.npz'); FN0[z['fid']] = z['n']; assert (Q['f'][z['fid']] == z['f']).all()
def faces(*pats): return np.isin(fp, [i for i, n in enumerate(PN) if any(n == p or (p.endswith('*') and n.startswith(p[:-1])) for p in pats)])
def ids(*pats): return [i for i, n in enumerate(PN) if any(n == p or (p.endswith('*') and n.startswith(p[:-1])) for p in pats)]
class Level:
    def __init__(s): s.v, s.f, s.n, s.src, s.grp, s.w, s.o, s.lab = [], [], [], [], [], [], 0, []
    def add(s, name, v, f, n, w, grp, src=None):
        """n: (F,3,3) corner normals"""
        v = np.asarray(v, float); f = np.asarray(f, int); s.v.append(v); s.f.append(f + s.o); s.o += len(v); s.n.append(n); s.src.append(v if src is None else src); g = np.full((len(f), 12), -1); grp = grp[:12] if len(grp) <= 12 else grp
        g = np.full((len(f), 80), -1); g[:, :len(grp)] = grp; s.grp.append(g); s.w.append(w); s.lab += [name] * len(f)
    def save(s, f):
        v, F, n = np.vstack(s.v), np.vstack(s.f), np.vstack(s.n); fn = un(np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]])); assert (np.linalg.norm(np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]), axis=1) > 1e-9).all(), 'empty triangle'
        n = un(n); d = np.einsum('fkc,fc->fk', n, fn); n = np.where((d < .15)[..., None], un(n + fn[:, None] * (.35 - d)[..., None]), n); w = np.vstack(s.w); assert np.allclose(w.sum(1), 1)
        g = np.vstack(s.grp); np.savez(f, v=v, f=F, n=n, src=np.vstack(s.src), grp=g[:, :max(1, (g >= 0).sum(1).max())], w=w, lab=np.array(s.lab)); c = {}
        for l, k in zip(*np.unique([x.split('.')[0] for x in s.lab], return_counts=True)): c[str(l)] = int(k)
        print(f.stem, len(F), 'triangles', c, flush=True)
def near_w(v, fm):
    """weights of the nearest LOD0 vertex among the faces fm"""
    i = np.unique(Q['f'][fm]); return Q['w'][i[cKDTree(Q['v'][i]).query(v)[1]]]
def section(tri, c, d, e1, e2):
    h = (tri - c) @ d; out = []
    for a, b in ((0, 1), (1, 2), (2, 0)): m = (h[:, a] < 0) != (h[:, b] < 0); t = (h[m, a] / (h[m, a] - h[m, b]))[:, None]; out.append(tri[m, a] * (1 - t) + tri[m, b] * t)
    x = np.vstack(out); return np.c_[(x - c) @ e1, (x - c) @ e2] if len(x) >= 3 else None
def shape(x):
    """hull of a section -> centre, S (maps the unit circle onto the ellipse with the hull's second moments), mean width"""
    h = x[ConvexHull(x).vertices]; q = np.roll(h, -1, 0); cr = h[:, 0] * q[:, 1] - h[:, 1] * q[:, 0]; A = cr.sum() / 2; c = ((h + q) * cr[:, None]).sum(0) / (6 * A); h = h - c; q = q - c; M = np.zeros((2, 2))
    for i in range(2):
        for j in range(2): M[i, j] = (cr * 0 + (h[:, 0] * q[:, 1] - h[:, 1] * q[:, 0])) @ (2 * h[:, i] * h[:, j] + 2 * q[:, i] * q[:, j] + h[:, i] * q[:, j] + q[:, i] * h[:, j]) / 24
    l, U = np.linalg.eigh(M / A); return c, U @ np.diag(2 * np.sqrt(np.maximum(l, 1e-10))) @ U.T, np.linalg.norm(q - h, axis=1).sum() / np.pi
def choose(X, K, keep=()):
    """K of the T samples so that straight lines between them follow X best"""
    T = len(X); E = np.full((T, T), np.inf)
    for i in range(T):
        for j in range(i + 1, T): t = np.linspace(0, 1, j - i + 1)[:, None]; E[i, j] = ((X[i] * (1 - t) + X[j] * t - X[i:j + 1]) ** 2).sum()
    D = np.full((K, T), np.inf); B = np.zeros((K, T), int); D[0, 0] = 0
    for k in range(1, K):
        for j in range(1, T): a = D[k - 1, :j] + E[:j, j]; B[k, j] = a.argmin(); D[k, j] = a.min()
    r = [T - 1]
    for k in range(K - 1, 0, -1): r.append(B[k, r[-1]])
    return r[::-1]
def fit(r, *A):
    """values at the chosen sections so that straight lines between them follow the whole profile (least squares), not only the places themselves"""
    T = len(A[0]); H = np.array([np.interp(np.arange(T), r, e) for e in np.eye(len(r))]).T; return [np.linalg.lstsq(H, a.reshape(T, -1), rcond=None)[0].reshape(len(r), *a.shape[1:]) for a in A]
def loft(rings, normals, cap=(True, True)):
    """closed bar through rings (m,k,3) that run counter-clockwise seen from the far end; smooth round it, flat caps"""
    m, k = rings.shape[:2]; v = rings.reshape(-1, 3); vn = normals.reshape(-1, 3); f, n = [], []
    for i in range(m - 1):
        for j in range(k):
            a, b, c, d = i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j
            for t in ((a, b, c), (a, c, d)) if np.linalg.norm(v[a] - v[c]) <= np.linalg.norm(v[b] - v[d]) else ((a, b, d), (b, c, d)): f.append(t); n.append(vn[list(t)])
    for e, on in ((0, cap[0]), (m - 1, cap[1])):
        if on:
            for j in range(1, k - 1): t = (e * k, e * k + j, e * k + j + 1); t = t if e else t[::-1]; g = np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]); f.append(t); n.append(np.repeat(un(g)[None], 3, 0))
    f = np.array(f); n = np.array(n); vol = np.einsum('fi,fi->f', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum()
    return (v, f, n) if vol > 0 else (v, f[:, ::-1], np.where(np.arange(len(f))[:, None, None] < (m - 1) * k * 2, n[:, ::-1], -n[:, ::-1]))
def bar(L, name, pats, K, k, grow=1., axis=None, ends=(.012, .988), cap=(True, True), up=(0, -1, 0), squash=None, w=None, at=None, turn=0.):
    fm = faces(*pats); tri = Q['v'][Q['f'][fm]]; X = tri.reshape(-1, 3)
    if axis is None: x = X - X.mean(0); d = np.linalg.svd(x, full_matrices=False)[2][0]
    else: d = un(np.array(axis, float))
    if d[np.abs(d).argmax()] < 0: d = -d
    u_ = np.array(up, float); u_ = u_ - (u_ @ d) * d; e1 = un(u_) if np.linalg.norm(u_) > .2 else un(np.cross(d, [1, 0, 0])); e2 = np.cross(d, e1); h = X @ d; o = X.mean(0); o = o - (o @ d) * d; T = 41 if at is None else len(at); ts = np.linspace(0, 1, T) if at is None else np.array(at, float); lo, hi = h.min(), h.max(); C_, S_, W_ = [], [], []
    for t in ts:
        x = None; q = np.clip(t, .035, .965)
        while x is None: x = section(tri, o + d * (lo + (hi - lo) * q), d, e1, e2); q += .01 if q < .5 else -.01
        c, S, w_ = shape(x); C_.append(c); S_.append(S); W_.append(w_)
    C_, S_, W_ = np.array(C_), np.array(S_), np.array(W_); r = choose(np.c_[C_, S_.reshape(-1, 4)] * 1000, K) if at is None else list(range(T)); Cf, Sf, Wf = fit(r, C_, S_, W_) if at is None else (C_, S_, W_); Wf = np.maximum(Wf, W_[r] * .6); a = np.pi * 2 * np.arange(k) / k + np.radians(turn); U = np.c_[np.cos(a), np.sin(a)]; R_, N_ = [], []
    for m_, i in enumerate(r):
        S = S_[i] if np.linalg.eigvalsh(Sf[m_]).min() < 1e-4 else Sf[m_]; y = U @ S; y *= Wf[m_] * grow / (np.linalg.norm(np.roll(y, -1, 0) - y, axis=1).sum() / np.pi)
        if squash is not None: y = y * np.array(squash)
        t = ends[0] if m_ == 0 and ends[0] < 0 else np.clip(ts[i], *ends); c = Cf[m_]; R_.append(o + d * (lo + (hi - lo) * t) + (c[0] + y[:, :1]) * e1 + (c[1] + y[:, 1:]) * e2); g = U @ np.linalg.inv(S_[i]); g = un(g); N_.append(g[:, :1] * e1 + g[:, 1:] * e2)
    v, f, n = loft(np.array(R_), np.array(N_), cap); L.add(name, v, f, n, near_w(v, fm) if w is None else w(v), ids(*pats))
def comps(f):
    i, g = np.unique(f, return_inverse=True); g = g.reshape(-1, 3); e = np.vstack([g[:, :2], g[:, 1:]]); return i, g, connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(i),) * 2), False)[1][g[:, 0]]
def smooth_n(v, f, fm):
    """LOD0's normal at the corner, from the nearest face that looks the same way"""
    tri = Q['v'][Q['f'][fm]]; n0 = FN0[fm]; fn0 = un(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); fn = un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); out = np.zeros((len(f), 3, 3)); c0 = tri.mean(1); s = tri * .7 + c0[:, None] * .3
    for i in range(len(f)):
        ok = fn0 @ fn[i] > .3
        for k in range(3): d = np.linalg.norm(s - v[f[i, k]], axis=2) + 9 * ~ok[:, None]; j = np.unravel_index(d.argmin(), d.shape); out[i, k] = n0[j] if ok[j[0]] else fn[i]
    return out
def fans(V, g):
    """vertices where two sheets touch become two, so that every edge has two faces (qslim wants that)"""
    e = {}; [e.setdefault((min(a, b), max(a, b)), []).append(i) for i, t in enumerate(g) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]; g2 = g.copy(); src = list(range(len(V)))
    for v in range(len(V)):
        fs = np.flatnonzero((g == v).any(1)); lab = {i: i for i in fs}
        def root(i):
            while lab[i] != i: i = lab[i]
            return i
        for (a, b), q in e.items():
            if v in (a, b) and len(q) == 2: lab[root(q[0])] = root(q[1])
        for n, r in enumerate(sorted({root(i) for i in fs})):
            if n: src.append(v); [g2.__setitem__((i, np.flatnonzero(g[i] == v)[0]), len(src) - 1) for i in fs if root(i) == r]
    return V[src], g2
def slim(L, name, pats, m, grow=0., w=None):
    """each part on its own to m triangles"""
    for p in ids(*pats):
        fm = fp == p; i, g = np.unique(Q['f'][fm], return_inverse=True); g = g.reshape(-1, 3); V = Q['v'][i]
        if m >= len(g): U, G = V, g
        else:
            V, g = fans(V, g); r = igl.qslim(np.asfortranarray(V), np.asfortranarray(g.astype(np.int32)), m, False); assert len(r[1]), PN[p]; U, G = np.array(r[0]), np.array(r[1]); j = np.unique(G); G = np.searchsorted(j, G); U = U[j]; a = np.linalg.norm(np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]), axis=1); G = G[a > 1e-8]
            mom = lambda v, f: (lambda t, a: (lambda c: (c, sum((a[:, None, None] * ((t[:, i] - c)[:, :, None] * (t[:, j] - c)[:, None, :])).sum(0) for i in range(3) for j in range(3)) / a.sum() / 9))((t.mean(1) * a[:, None]).sum(0) / a.sum()))(v[f], np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1))
            (c0, M0), (c1, M1) = mom(V, g), mom(U, G); E = np.linalg.eigh(M0)[1]; sc = np.sqrt(np.einsum('ij,ik,kj->j', E, M0, E) / np.einsum('ij,ik,kj->j', E, M1, E)); U = c0 + ((U - c1) @ E * np.clip(sc, .9, 1.25)) @ E.T; m_ = U.mean(0); U = m_ + (U - m_) * np.clip(np.sqrt(ConvexHull(V).area / ConvexHull(U).area), .85, 1.15); a0, a1 = V @ E, U @ E; x_ = np.ptp(a0, axis=0); k_ = x_.argmax()
            if x_[k_] > 3 * np.sort(x_)[1]: a1[:, k_] = a0[:, k_].min() + (a1[:, k_] - a1[:, k_].min()) * x_[k_] / np.ptp(a1[:, k_]); U = a1 @ E.T      # a long bone keeps its length: the joints stay closed
            # as wide, high and deep as before
            grow_ = grow
            fn = np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]); vn = np.zeros_like(U); [np.add.at(vn, G[:, k], fn) for k in range(3)]; U = U + un(vn) * grow_
        W = near_w(U, fm) if w is None else w(U); L.add(PN[p], U, G, smooth_n(U, G, fm), W, [p])
def rings(name):
    i = np.flatnonzero(Q['part'] == PN.index(name)); return Q['v'][i].reshape(-1, 5, 3)
def rib_rows(S, count, th):
    """count ribs a side between the ten real ones -> (centres (count,9,3), half axes) at nine places from spine to front"""
    R_ = []
    for r in range(10):
        a = rings(f'Rib.{r}.{S}'); x = np.linspace(0, len(a) - 1, 9); i = np.minimum(x.astype(int), len(a) - 2); t = (x - i)[:, None, None]; R_.append(a[i] * (1 - t) + a[i + 1] * t)
    return np.array(R_)
def ribs(L, count, K, k, thick=1., high=None, where=None, cap=(True, True)):
    """count = 10: the real ones"""
    for S in 'LR':
        A = rib_rows(S, count, thick); X = np.linspace(0, 9, count) if where is None else np.array(where, float); hi = (10 / count if high is None else high)
        for q, x in enumerate(X):
            i = min(int(x), 8); t = x - i; ring = A[i] * (1 - t) + A[i + 1] * t; near = int(round(x)); real = A[near]; c, c0 = ring.mean(1), real.mean(1); d = un(np.gradient(c, axis=0)); d0 = un(np.gradient(c0, axis=0)); prof = []
            for j in range(9):
                e1 = np.array([0, 0, 1.]) - d[j, 2] * d[j]; e1 = un(e1); e2 = np.cross(d[j], e1); y = ring[j] - c[j]; y = np.c_[y @ e1, y @ e2]; _, s_, w_ = shape(y); prof.append((e1, e2, s_, w_))
            r = choose(np.c_[c * 1000, np.array([p[2].ravel() for p in prof]) * 1000], K); cf, sf, wf = fit(r, c, np.array([p[2] for p in prof]), np.array([p[3] for p in prof])); R_, N_, S_ = [], [], []
            for m_, j in enumerate(r):
                e1, e2, s_, w_ = prof[j]; s_, w_ = sf[m_], wf[m_]; w_ *= thick; o_ = un(np.array([c[j, 0], c[j, 1] + .035, 0])); a = np.arctan2(o_ @ e2, o_ @ e1) + np.pi + np.pi * 2 * np.arange(k) / k; U = np.c_[np.cos(a), np.sin(a)]; y = U @ s_; y *= w_ / (np.linalg.norm(np.roll(y, -1, 0) - y, axis=1).sum() / np.pi); g = un(U @ np.linalg.inv(s_)); f1 = np.array([0, 0, 1.]) - d0[j, 2] * d0[j]; f1 = un(f1); f2 = np.cross(d0[j], f1)
                S_.append(c0[j] + y[:, :1] * f1 + y[:, 1:] * f2); y = y * [hi, 1]; R_.append(cf[m_] + y[:, :1] * e1 + y[:, 1:] * e2); N_.append(g[:, :1] * e1 + g[:, 1:] * e2)
            v, f, n = loft(np.array(R_), np.array(N_), cap); fm = faces(f'Rib.{near}.{S}'); L.add(f'Rib.{q}.{S}', v, f, n, near_w(v, fm), ids(f'Rib.{near}.{S}'), np.array(S_).reshape(-1, 3))
def vertebrae(L, k=5, arms=True, every=1):
    """body as a short bar, each process as a three-sided point"""
    for p in ids('Neck.*', 'Chestbone.*', 'Lumbar.*'):
        fm = np.flatnonzero(fp == p); i, g, c = comps(Q['f'][fm]); V = Q['v'][i]; W = Q['w'][i[0]]
        for q in np.unique(c):
            G = g[c == q]; j = np.unique(G); X = V[j]
            if q == c[np.argmax([ (c == c_).sum() for c_ in c])]:
                x = np.c_[X[:, 0], X[:, 1]]; _, S, _ = shape(x); z0, z1 = X[:, 2].min(), X[:, 2].max(); zc = X[:, 2].mean(); sl = np.linalg.lstsq(np.c_[X[:, 1] - X[:, 1].mean(), np.ones(len(X))], X[:, 2], rcond=None)[0][0]; top = X[:, 2] - sl * (X[:, 1] - X[:, 1].mean()) > zc; R_, N_ = [], []
                for m in (~top, top):
                    c_, S, wd = shape(np.c_[X[m, 0], X[m, 1]]); a = 2 * np.pi * np.arange(k) / k - np.pi / 2; U = np.c_[np.cos(a), np.sin(a)]; y = U @ S; y *= wd / (np.linalg.norm(np.roll(y, -1, 0) - y, axis=1).sum() / np.pi); h_ = X[m, 2] - sl * (X[m, 1] - X[:, 1].mean()); zz = h_.mean() * .2 + .8 * (h_.max() if m is top else h_.min()); y = y + c_; R_.append(np.c_[y, zz + sl * (y[:, 1] - X[:, 1].mean())]); N_.append(np.c_[un(U @ np.linalg.inv(S)), np.zeros(k)])
                v, f, n = loft(np.array(R_), np.array(N_)); L.add(PN[p], v, f, n, np.repeat(W[None], len(v), 0), [p])
            elif arms:
                b = X[[len(set(map(tuple, []))) or m for m in range(len(X))]]; far = X[np.linalg.norm(X[:, :2] - V[:, :2].mean(0), axis=1).argmax()]; e = np.vstack([G[:, :2], G[:, 1:], G[:, ::2]]); e = np.sort(e, 1); ue, ct = np.unique(e, axis=0, return_counts=True); rim = V[np.unique(ue[ct == 1])]
                if len(rim) < 3: continue
                d = un(far - rim.mean(0)); e1 = un(np.array([0, 0, 1.]) - d[2] * d); e2 = np.cross(d, e1); y = np.c_[(rim - rim.mean(0)) @ e1, (rim - rim.mean(0)) @ e2]; hh, ww = np.abs(y).max(0); base = rim.mean(0) + np.array([hh * 1.0 * e1, -hh * .7 * e1 + ww * e2, -hh * .7 * e1 - ww * e2]); tip = far + d * .001; v = np.vstack([base, tip]); f = np.array([(0, 1, 3), (1, 2, 3), (2, 0, 3)]); g_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
                if (g_ * (v[f].mean(1) - (rim.mean(0) * .5 + tip * .5))).sum() < 0: f = f[:, ::-1]; g_ = -g_
                vn = np.vstack([un(base - rim.mean(0)), d]); L.add(PN[p], v, f, un(vn[f] + .6 * un(g_)[:, None]), np.repeat(W[None], 4, 0), [p])
def cutlass(L, m):
    s = np.load(P / 'work/frozen/geo_Sword.npz'); pn = [str(x) for x in np.load(P / 'work/frozen/Sword.npz')['parts']]
    for p, c in m.items():
        fm = s['part'] == pn.index(p); i, g = np.unique(s['f'][fm], return_inverse=True); g = g.reshape(-1, 3); V, g = fans(s['v'][i], g); r = igl.qslim(np.asfortranarray(V), np.asfortranarray(g.astype(np.int32)), c, False); U, G = np.array(r[0]), np.array(r[1]); j = np.unique(G); G = np.searchsorted(j, G); U = U[j]; tri = V[g]; n0 = s['n'][fm]; fn0 = un(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); fn = un(np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]])); N = np.zeros((len(G), 3, 3))
        for a in range(len(G)):
            ok = fn0 @ fn[a] > .3
            for k in range(3): d = np.linalg.norm(tri * .7 + tri.mean(1)[:, None] * .3 - U[G[a, k]], axis=2) + 9 * ~ok[:, None]; q = np.unravel_index(d.argmin(), d.shape); N[a, k] = n0[q] if ok[q[0]] else fn[a]
        L.add(p, U, G, N, np.ones((len(U), 1)), [pn.index(p)])
if __name__ == '__main__':
    for lv in sys.argv[1:] or list(SPEC):
        L = Level()
        for op, *a in SPEC[lv]:
            kw = a.pop() if a and isinstance(a[-1], dict) else {}
            if op == 'ribs': ribs(L, *a, **kw)
            elif op == 'vertebrae': vertebrae(L, *a, **kw)
            elif op == 'cutlass': cutlass(L, kw)
            else:
                name, pats, *a = a; pats = pats.split()
                for S in ('L', 'R') if any('@' in p for p in pats) else ('',): globals()[op](L, name + ('.' + S if S else ''), [p.replace('@', S) for p in pats], *a, **kw)
        L.save(O / f'geo_{lv}.npz')
