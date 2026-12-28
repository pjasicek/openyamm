"""far_geo.py [levels 1 2 3 s0 s1 s2 s3]: the far levels (1..3) and shadow copies (s0..s3) after scripts/far.json, laid along LOD0's parts -> work/reduce/geo_<level>.npz. Runs in partuv_venv (igl). Method and helpers after mm6_ske_opus.
Every loose piece on its own: slim = quadrics to m triangles, then back to LOD0's width, depth and height; join = several cloth parts welded and thinned together, so that no seam opens; bar = a closed bar through chosen sections with LOD0's mean width;
chain = one bar along the joints of a finger; hull = the hull of several small pieces; keep = as in LOD0. v, f corners; n corner normals; src where on LOD0 the texture is read; grp the LOD0 parts it may be read from; w weights; lab names."""
import sys, json, builtins
from pathlib import Path
import numpy as np, igl
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, cKDTree
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; O.mkdir(exist_ok=True); un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
R = np.load(P / 'work/frozen/rig.npz', allow_pickle=True); PN = [str(x) for x in R['parts']]; Z = [np.load(P / f'work/frozen/geo_{g}.npz') for g in ('Body', 'Head', 'Bow')]; Q = dict(v=R['v'].astype(float), w=R['w'].astype(float), f=np.concatenate([z['f'] for z in Z]).astype(int)); fp = np.concatenate([z['part'] for z in Z]); FN0 = np.concatenate([z['n'] for z in Z]).astype(float); SPEC = json.loads((P / 'scripts/far.json').read_text())
NF = len(fp); USED = np.zeros(NF, bool)
def ids(*pats): pats = [q.partition('#')[0] for q in pats]; r = [i for i, n in enumerate(PN) if any(n == p or (p.endswith('*') and n.startswith(p[:-1])) for p in pats)]; assert r, pats; return r
def faces(*pats):
    m = np.zeros(NF, bool)
    for q in pats:
        n, _, k = q.partition('#'); a = np.isin(fp, ids(n))
        if k: b = pieces(a)[int(k)]; a[:] = False; a[b] = True
        m |= a
    USED[m] = True; return m
class Level:
    def __init__(s): s.v, s.f, s.n, s.src, s.grp, s.w, s.o, s.lab, s.first = [], [], [], [], [], [], 0, [], []
    def add(s, name, v, f, n, w, grp, src=None):
        v = np.asarray(v, float); f = np.asarray(f, int); s.v.append(v); s.f.append(f + s.o); s.o += len(v); s.n.append(n); s.src.append(v if src is None else src); g = np.full((len(f), 12), -1); assert len(grp) <= 12; g[:, :len(grp)] = grp; s.grp.append(g); s.w.append(w); s.lab += [name] * len(f)
    def save(s, f):
        v, F, n = np.vstack(s.v), np.vstack(s.f), np.vstack(s.n); c = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); ok = np.linalg.norm(c, axis=1) > 1e-9; F, n, c = F[ok], n[ok], c[ok]; lab = np.array(s.lab)[ok]; fn = un(c); n = un(n); d = np.einsum('fkc,fc->fk', n, fn); n = np.where((d < .15)[..., None], un(n + fn[:, None] * (.35 - d)[..., None]), n); w = np.vstack(s.w); t = np.argsort(-w, 1)[:, 4:]; np.put_along_axis(w, t, 0, 1); w[w < .01] = 0; w /= w.sum(1, keepdims=True)
        np.savez(f, v=v, f=F, n=n, src=np.vstack(s.src), grp=np.vstack(s.grp)[ok], w=w, lab=lab, first=np.array(s.first, dtype=str)); u, k = np.unique([x.split('|')[0] for x in lab], return_counts=True); print(f.stem, len(F), 'triangles', dict(zip(u.tolist(), k.tolist())), flush=True)
def near_w(v, fm):
    """weights at the nearest place of LOD0's surface among the faces fm"""
    F = Q['f'][np.flatnonzero(fm) if fm.dtype == bool else fm]; V_ = np.asfortranarray(Q['v']); r = igl.point_mesh_squared_distance(np.asfortranarray(np.asarray(v, float)), V_, np.asfortranarray(F)); j = np.asarray(r[1]).ravel().astype(int); x = np.asarray(r[2]).reshape(-1, 3); a, b, c = (Q['v'][F[j, k]] for k in range(3)); e1, e2, y = b - a, c - a, x - a; d11, d12, d22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); r1, r2 = (y * e1).sum(1), (y * e2).sum(1); dd = np.maximum(d11 * d22 - d12 ** 2, 1e-20); u, t = (d22 * r1 - d12 * r2) / dd, (d11 * r2 - d12 * r1) / dd; B = np.clip(np.c_[1 - u - t, u, t], 0, 1); B /= B.sum(1, keepdims=True); return np.einsum('nk,nkj->nj', B, Q['w'][F[j]])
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
def pieces(fm):
    k = np.flatnonzero(fm); _, _, c = comps(Q['f'][k]); return [k[c == q] for q in np.unique(c)]
def label(k): return f"{PN[fp[k[0]]]}|{k[0]}"
def qs(V, g, m): V, g = fans(V, g); r = igl.qslim(np.asfortranarray(V), np.asfortranarray(g.astype(np.int32)), m, False); U, G = np.array(r[0]), np.array(r[1]).astype(int); j = np.unique(G); G = np.searchsorted(j, G); U = U[j]; a = np.linalg.norm(np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]), axis=1); return U, G[a > 1e-8]
def border(g): e = np.sort(np.r_[g[:, :2], g[:, 1:], g[:, [2, 0]]], 1); u, c = np.unique(e, axis=0, return_counts=True); return u[c == 1]
def to_rim(V, g, U, G, down):
    """the open edge over the brow, which thinning lifts off the forehead, back down by so much (m); the rest of the edge stays"""
    q = V[np.unique(border(g))]; top = q[(np.abs(q[:, 0]) < .05) & (q[:, 1] < q[:, 1].mean())]; top = top[top[:, 2] > top[:, 2].max() - .012]; U = U.copy(); j = np.unique(border(G)); j = j[(np.abs(U[j, 0]) < .075) & (np.abs(U[j, 1] - top[:, 1].mean()) < .05) & (U[j, 2] > top[:, 2].mean() - .02)]
    print('brow edge', np.round(top.mean(0), 3), 'thinned', np.round(U[j], 3).tolist()); U[j, 2] -= down; return U
def to_edge(V, g, U, G, lim):
    """open edges of a thinned piece back onto the line of its old open edge (thinning pulls them in)"""
    a, b = V[border(g)].transpose(1, 0, 2); U = U.copy()
    for q in np.unique(border(G)): t = np.clip(((U[q] - a) * (b - a)).sum(1) / np.maximum(((b - a) ** 2).sum(1), 1e-12), 0, 1); x = a + t[:, None] * (b - a); d = np.linalg.norm(x - U[q], axis=1); j = d.argmin(); U[q] = x[j] if d[j] < lim else U[q]
    return U
def mom(v, f): t = v[f]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); c = (t.mean(1) * a[:, None]).sum(0) / a.sum(); return c, sum((a[:, None, None] * ((t[:, i] - c)[:, :, None] * (t[:, j] - c)[:, None, :])).sum(0) for i in range(3) for j in range(3)) / a.sum() / 9
def fill(V, g, U, G, lim=(.9, 1.25)):
    """back to the old spread along the three main directions"""
    (c0, M0), (c1, M1) = mom(V, g), mom(U, G); E = np.linalg.eigh(M0)[1]; sc = np.sqrt(np.einsum('ij,ik,kj->j', E, M0, E) / np.maximum(np.einsum('ij,ik,kj->j', E, M1, E), 1e-12)); U = c0 + ((U - c1) @ E * np.clip(sc, *lim)) @ E.T; a0, a1 = V @ E, U @ E; x_ = np.ptp(a0, axis=0); k_ = x_.argmax()
    if x_[k_] > 3 * np.sort(x_)[1]: a1[:, k_] = a0[:, k_].min() + (a1[:, k_] - a1[:, k_].min()) * x_[k_] / np.ptp(a1[:, k_]); U = a1 @ E.T
    return U
def own_n(U, G, c=.6):
    """normals of the thinned piece itself, sharp where two faces meet at more than 53 degrees"""
    a = np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]); u = un(a); out = np.zeros((len(G), 3, 3))
    for i in range(len(G)):
        for q in range(3): m = (G == G[i, q]).any(1) & (u @ u[i] > c); out[i, q] = un(a[m].sum(0))
    return out
def put(L, name, U, G, k, grp=None, own=0): L.add(name, U, G, own_n(U, G) if own else smooth_n(U, G, k), near_w(U, k), grp or [int(fp[k[0]])])
def slim(L, pats, m, raw=0, grow=0., pick=None, small=0, max=10 ** 9, also=(), own=0):
    """pick = [start, step]: only every step-th piece of up to small faces (front and back of a thin sheet: one is enough, the far materials are double-sided)"""
    ks = pieces(faces(*pats)); ks = [k for k in ks if len(k) > small] + [k for k in ks if len(k) <= small][slice(pick[0], None, pick[1])] if pick else ks
    for k in ks:
        if len(k) > max: continue
        i, g = np.unique(Q['f'][k], return_inverse=True); g = g.reshape(-1, 3); V = Q['v'][i]; m_ = builtins.max(int(round(m if m > 1 else m * len(g))), 4 if len(g) > 2 else 2)
        if m_ >= len(g): U, G = V, g
        else: U, G = qs(V, g, m_); U = U if raw else fill(V, g, U, G); U = np.clip(U, V.min(0) - .001, V.max(0) + .001) if label(k).startswith(('Shoe', 'Bone.tarsus')) else U      # feet never past their own box: they and the corpse stay on the floor
        if grow: c = np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]); vn = np.zeros_like(U); [np.add.at(vn, G[:, q], c) for q in range(3)]; U = U + un(vn) * grow
        put(L, label(k), U, G, k, ([int(fp[k[0]])] + ids(*also)) if also else None, own); also and (faces(*also), L.first.append(label(k)))
def keep(L, pats): slim(L, pats, 10 ** 6)
def join(L, name, pats, m, also=(), grow=0., tol=1e-5, first=0, sheet=None, shell=0., hem=None, rim=0.):
    """also: parts that are only painted onto this one. sheet: a part of two layers (skirt): only the outer one is thinned; shell: its inner side comes back as a flipped copy of the thinned one, so much further in, so that the two cannot cross"""
    k = np.flatnonzero(faces(*pats)); two = np.zeros(len(k), bool)
    if sheet: t_ = Q['v'][Q['f'][k]]; c_ = t_.mean(1); two = np.isin(fp[k], ids(sheet)); q_ = c_[two, :2].mean(0); n_ = np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]); n_ = un(n_); out_ = (n_[:, :2] * un(c_[:, :2] - q_)).sum(1) > .3; zt = c_[two, 2].max(); k = k[~two | out_]
    f = Q['f'][k]; i = np.unique(f); t = cKDTree(Q['v'][i]); lead = np.arange(len(i)); [lead.__setitem__(b, min(lead[a], lead[b])) for a, b in sorted(t.query_pairs(tol))]; g = lead[np.searchsorted(i, f)]; g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 2] != g[:, 0])]; j, g = np.unique(g, return_inverse=True); g = g.reshape(-1, 3); U, G = qs(Q['v'][i[j]], g, m)
    if rim: U = to_rim(Q['v'][i[j]], g, U, G, rim)
    if grow: c = np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]); vn = np.zeros_like(U); [np.add.at(vn, G[:, q], c) for q in range(3)]; U = U + un(vn) * grow
    if also: faces(*also)
    if also or first: L.first.append(name)
    put(L, name, U, G, k, ids(*pats) + (ids(*also) if also else [])); w0_ = L.w[-1]
    if hem: c = np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]); vn = np.zeros_like(U); [np.add.at(vn, G[:, q], c) for q in range(3)]; zr = Q['v'][Q['f'][faces(hem[0])]][..., 2]; zc = U[G][..., 2]; g = G[zc.min(1) < U[:, 2].min() + hem[1] if hem[1] else (zc.mean(1) > zr.min()) & (zc.mean(1) < zr.max() + .01)][:, ::-1]; j, g = np.unique(g, return_inverse=True); g = g.reshape(-1, 3); faces(hem[0]); L.add(hem[0], (U - un(vn) * hem[2])[j], g, un(-un(vn)[j])[g], w0_[j], ids(hem[0]))      # the dark side of an open hem: a flipped copy of the thinned cloth, so that lining and cloth end on the same line and cannot cross; height 0 = as high as the lining itself reaches
    if shell: c = np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]); vn = np.zeros_like(U); [np.add.at(vn, G[:, q], c) for q in range(3)]; g = G[U[G][..., 2].mean(1) < zt - .03][:, ::-1]; j, g = np.unique(g, return_inverse=True); g = g.reshape(-1, 3); w_ = w0_[j]; V_ = (U - un(vn) * shell)[j]; kk = np.flatnonzero(faces(sheet)); L.add(name + 'In', V_, g, un(-un(vn)[j])[g], w_, ids(sheet))
def rest(L, pats, other, dist, m, low=9., front=9., grow=0., edge=0., out=0.):
    """the faces of a lining that are not the other part's inner side (further than dist from it, lower than low, in front of front): the dark piece across the throat"""
    k = np.flatnonzero(faces(*pats)); u = USED.copy(); o = Q['v'][Q['f'][faces(*other)]]; USED[:] = u; c = Q['v'][Q['f'][k]].mean(1); d = np.sqrt(np.asarray(igl.point_mesh_squared_distance(c, o.reshape(-1, 3), np.arange(len(o) * 3).reshape(-1, 3))[0])).ravel(); k = k[(d > dist) & (c[:, 2] < low) & (c[:, 1] < front)]
    for q in pieces(np.isin(np.arange(len(Q['f'])), k)):
        i, g = np.unique(Q['f'][q], return_inverse=True); g = g.reshape(-1, 3); V = Q['v'][i]; n = max(int(round(m * len(q) / len(k))), 2); U, G = qs(V, g, n) if n < len(g) else (V, g)
        if edge: V, g = fans(V, g); U = to_edge(V, g, U, G, edge)
        if out:      # the open edge so much further on in its own plane, under the cloth beside it
            B = {tuple(x) for x in border(G).tolist()}; mv = np.zeros_like(U)
            for t in G:
                for j in range(3):
                    a, b, c_ = t[j], t[(j + 1) % 3], t[(j + 2) % 3]
                    if (min(a, b), max(a, b)) in B: h = U[a] - U[c_]; z = un(U[b] - U[a]); h = un(h - (h @ z) * z); mv[a] += h; mv[b] += h
            U = U + un(mv) * out
        if grow: e = np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]); vn = np.zeros_like(U); [np.add.at(vn, G[:, j], e) for j in range(3)]; U = U + un(vn) * grow
        put(L, label(q), U, G, q)
def bar(L, pats, K, k, grow=1., ends=(.012, .988), cap=(True, True), turn=0., at=None, group=False, name=None, min=0):
    fm = faces(*pats)
    for q in ([np.flatnonzero(fm)] if group else [k_ for k_ in pieces(fm) if len(k_) >= min]): bar1(L, name or label(q), q, ids(*pats) if group else [int(fp[q[0]])], K, k, grow, ends, cap, turn, at)
def bar1(L, name, kf, grp, K, k, grow, ends, cap, turn, at, d=None):
    tri = Q['v'][Q['f'][kf]]; X = tri.reshape(-1, 3); d = np.linalg.svd(X - X.mean(0), full_matrices=False)[2][0] if d is None else d; d = d if d[np.abs(d).argmax()] > 0 else -d; u_ = np.array([0, -1., 0]); u_ = u_ - (u_ @ d) * d; e1 = un(u_) if np.linalg.norm(u_) > .2 else un(np.cross(d, [1, 0, 0])); e2 = np.cross(d, e1); h = X @ d; o = X.mean(0); o = o - (o @ d) * d; T = 41 if at is None else len(at); ts = np.linspace(0, 1, T) if at is None else np.array(at, float); lo, hi = h.min(), h.max(); C_, S_, W_ = [], [], []
    for t in ts:
        x = None; q = np.clip(t, .035, .965)
        while x is None: x = section(tri, o + d * (lo + (hi - lo) * q), d, e1, e2); q += .01 if q < .5 else -.01
        c, S, w_ = shape(x); C_.append(c); S_.append(S); W_.append(w_)
    C_, S_, W_ = np.array(C_), np.array(S_), np.array(W_); r = choose(np.c_[C_, S_.reshape(-1, 4)] * 1000, K) if at is None else list(range(T)); Cf, Sf, Wf = fit(r, C_, S_, W_) if at is None else (C_, S_, W_); Wf = np.maximum(Wf, W_[r] * .6); a = np.pi * 2 * np.arange(k) / k + np.radians(turn); U = np.c_[np.cos(a), np.sin(a)]; R_, N_ = [], []
    for m_, i in enumerate(r):
        S = S_[i] if np.linalg.eigvalsh(Sf[m_]).min() < 1e-4 else Sf[m_]; y = U @ S; y *= Wf[m_] * grow / (np.linalg.norm(np.roll(y, -1, 0) - y, axis=1).sum() / np.pi); t = np.clip(ts[i], *ends); c = Cf[m_]; R_.append(o + d * (lo + (hi - lo) * t) + (c[0] + y[:, :1]) * e1 + (c[1] + y[:, 1:]) * e2); g = un(U @ np.linalg.inv(S_[i])); N_.append(g[:, :1] * e1 + g[:, 1:] * e2)
    v, f, n = loft(np.array(R_), np.array(N_), tuple(cap)); L.add(name, v, f, n, near_w(v, kf), grp)
def chain(L, name, seq, k=3, grow=1., cap=(True, True), skip=()):
    """a finger: seq = its joints' parts from the root to the tip; rings at the root, between two parts, at the tip"""
    kf = np.concatenate([np.flatnonzero(faces(p)) for p in seq]); X = [Q['v'][np.unique(Q['f'][faces(p)])] for p in seq]; c = np.array([x.mean(0) for x in X]); w = np.array([np.sort(np.linalg.svd(x - x.mean(0), full_matrices=False)[1])[:2].mean() / np.sqrt(len(x)) * 2 * 1.41 for x in X]); a = c[0] + (c[0] - (c[1] if len(c) > 1 else c[0])) * .5; b = c[-1] + (c[-1] - (c[-2] if len(c) > 1 else c[-1])) * .6; P_ = [a] + [(c[i] + c[i + 1]) / 2 for i in range(len(c) - 1)] + [b]; W_ = [w[0]] + [(w[i] + w[i + 1]) / 2 for i in range(len(c) - 1)] + [w[-1] * .85]; o = [i for i in range(len(P_)) if i not in skip]; P_, W_ = np.array(P_)[o], np.array(W_)[o]; t = un(np.gradient(P_, axis=0)); e = un(np.cross(t[0], P_[-1] - P_[0] + [1e-3, 2e-3, 3e-3])); R_, N_ = [], []
    for i in range(len(P_)): e1 = un(e - (e @ t[i]) * t[i]); e2 = np.cross(t[i], e1); q = 2 * np.pi * np.arange(k) / k; u = np.cos(q)[:, None] * e1 + np.sin(q)[:, None] * e2; R_.append(P_[i] + u * W_[i] * .5 * grow * np.pi / (k * np.sin(np.pi / k))); N_.append(u); e = e1
    v, f, n = loft(np.array(R_), np.array(N_), tuple(cap)); L.add(name, v, f, n, near_w(v, kf), [int(x) for x in np.unique(fp[kf])])
def hull(L, name, pats, m, grow=1., also=()):
    k = np.flatnonzero(faces(*pats)); X = Q['v'][np.unique(Q['f'][k])]; h = ConvexHull(X); f = h.simplices; n = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]); fl = (n * h.equations[:, :3]).sum(1) < 0; f[fl] = f[fl][:, ::-1]; j, g = np.unique(f, return_inverse=True); g = g.reshape(-1, 3); V = X[j]; U, G = qs(V, g, m) if m < len(g) else (V, g); U = fill(V, g, U, G); c = U.mean(0); U = c + (U - c) * grow; fn = un(np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]])); vn = np.zeros_like(U); [np.add.at(vn, G[:, q], fn) for q in range(3)]; L.add(name, U, G, un(.5 * un(vn)[G] + .5 * fn[:, None]), near_w(U, k), (ids(*pats) + (ids(*also) if also else []))[:12]); also and (faces(*also), L.first.append(name))
def tube(L, pats, K, k=3, grow=1., cap=(True, True)):
    """a rib: a bent bar along the way over the surface from one end to the other, each ring with the section's own width and thickness"""
    from scipy.sparse.csgraph import dijkstra
    for kf in pieces(faces(*pats)):
        i, g = np.unique(Q['f'][kf], return_inverse=True); g = g.reshape(-1, 3); V = Q['v'][i]; t = cKDTree(V); ld = np.arange(len(V)); [ld.__setitem__(b, min(ld[a], ld[b])) for a, b in sorted(t.query_pairs(1e-5))]; e = ld[np.vstack([g[:, :2], g[:, 1:], g[:, [2, 0]]])]; E = coo_matrix((np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) + 1e-9, (e[:, 0], e[:, 1])), (len(V),) * 2).tocsr(); u = np.unique(ld)
        d = dijkstra(E, False, u[0])[u]; a = u[np.where(np.isfinite(d), d, -1).argmax()]; d = dijkstra(E, False, a)[u]; X = V[u]; X = X[np.isfinite(d)]; d = d[np.isfinite(d)]; tri = V[g]; Y = (tri[:, :, None] * .6 + np.roll(tri, -1, 1)[:, :, None] * .4).reshape(-1, 3); dy = d[cKDTree(X).query(Y)[1]]; X = np.vstack([X, Y]); d = np.r_[d, dy]; T = 21; ts = np.linspace(0, d.max(), T); h = d.max() / 9
        C = np.array([np.average(X, axis=0, weights=np.exp(-((d - x) / h) ** 2)) for x in ts]); r = choose(C * 1000, K); tan = un(np.gradient(C, axis=0)); C[0] = X[d < h * .4].mean(0) if (d < h * .4).any() else C[0]; C[-1] = X[d > d.max() - h * .4].mean(0); R_, N_ = [], []; q = 2 * np.pi * np.arange(k) / k; e = None
        for j in r:
            z = tan[j]; e1 = un(np.cross(z, [0, 0, 1.]) if e is None else e - (e @ z) * z); e = e1; e2 = np.cross(z, e1); c = np.argmin(np.linalg.norm(tri.mean(1) - C[j], axis=1)); x = None; o = C[j] if 0 < j < T - 1 else C[j] + (C[1] - C[0] if j == 0 else C[-2] - C[-1]) * 1.; near = np.linalg.norm(tri.mean(1) - o, axis=1) < max(h * 1.6, .03); x = section(tri[near], o, z, e1, e2)
            if x is None or len(x) < 3: W = un(X[np.abs(d - ts[j]) < h] - C[j]); S = np.eye(2) * .004; w = .008; cc = np.zeros(2)
            else: cc, S, w = shape(x)
            y = np.c_[np.cos(q), np.sin(q)]; p = y @ S; p *= w * grow / (np.linalg.norm(np.roll(p, -1, 0) - p, axis=1).sum() / np.pi); b = C[j] + (cc[0] * e1 + cc[1] * e2 if 0 < j < T - 1 else 0); R_.append(b + p[:, :1] * e1 + p[:, 1:] * e2); m = un(y @ np.linalg.inv(S)); N_.append(m[:, :1] * e1 + m[:, 1:] * e2)
        v, f, n = loft(np.array(R_), np.array(N_), tuple(cap)); L.add(label(kf), v, f, n, near_w(v, kf), [int(fp[kf[0]])])
def riser(L, pats, n=6):
    """the riser as a plain box with its three holes really open, n corners each"""
    from scipy.spatial import Delaunay
    for k in pieces(faces(*pats)):
        X = Q['v'][np.unique(Q['f'][k])]; c = X.mean(0); E = np.linalg.svd(X - c, full_matrices=False)[2]; E[2] = np.cross(E[0], E[1]); a = (X - c) @ E.T; hy, hz = np.abs(a[:, 1]).max(), np.abs(a[:, 2]).max(); lo, hi = a[:, 0].min(), a[:, 0].max(); w = 2 * np.pi * (np.arange(n) + .5) / n; r = .0175 * np.sqrt(2 * np.sqrt(2) / (n / 2 * np.sin(2 * np.pi / n))); H = [np.c_[x + r * np.cos(w), r * np.sin(w)] for x in (-.0499, .0002, .0502)]; p = np.vstack([[[lo, -hz * .96], [hi, -hz * .96], [hi, hz * .96], [lo, hz * .96]]] + H); t = Delaunay(p).simplices; m = p[t].mean(1); t = t[~np.any([np.linalg.norm(m - h.mean(0), axis=1) < r * .75 for h in H], 0)]; a1, a2 = p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]; ar = a1[:, 0] * a2[:, 1] - a1[:, 1] * a2[:, 0]; t[ar < 0] = t[ar < 0][:, ::-1]; N = len(p)
        V = np.vstack([np.c_[p[:, 0], np.full(N, s * hy * .98), p[:, 1]] for s in (1, -1)]); f = [*t[:, ::-1], *(t + N)]
        for ring in [[0, 1, 2, 3]] + [list(range(4 + n * q, 4 + n * q + n))[::-1] for q in range(3)]:
            for i, j in zip(ring, ring[1:] + ring[:1]): f += [(i, j, j + N), (i, j + N, i + N)]
        f = np.array(f); U = c + V @ E; vol = np.einsum('fi,fi->f', U[f[:, 0]] - c, np.cross(U[f[:, 1]] - c, U[f[:, 2]] - c)).sum(); f = f if vol > 0 else f[:, ::-1]; put(L, label(k), U, f, k)
def drop(L, pats): faces(*pats)
def tuck(L, n=6, most=.014):
    """shadow copies: every vertex goes in along its normal as far as the faces round it stand out of LOD0's surface (a shadow surface outside the seen one darkens it)"""
    V0, F0 = np.asfortranarray(Q['v']), np.asfortranarray(Q['f'].astype(np.int32)); v = np.vstack(L.v); f = np.vstack(L.f); st = v.copy(); rng = np.random.default_rng(0); lab = np.array(L.lab); thin = np.zeros(len(v), bool); [thin.__setitem__(np.unique(f[[x.startswith(q) for x in lab]]), True) for q in ('Bow.String', 'Bow.Spare', 'Bow.Arrow', 'Coat', 'Coif', 'Breeches', 'Boot', 'Glove')]      # thin ones stay, cloth is a hollow sheet and has its own grow
    for _ in range(n):
        c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); vn = np.zeros_like(v); [np.add.at(vn, f[:, q], c) for q in range(3)]; vn = un(vn); b = rng.dirichlet((1, 1, 1), 24); x = np.einsum('bk,fkc->fbc', b, v[f]).reshape(-1, 3); X = np.asfortranarray(x); d = np.sqrt(np.asarray(igl.point_mesh_squared_distance(X, V0, F0)[0])).ravel(); o = np.asarray(igl.winding_number(V0, F0, X)).ravel() < .5; e = np.where(o, d, 0).reshape(len(f), -1); a, w = np.zeros(len(v)), np.zeros(len(v))
        for q in range(3): np.add.at(a, f[:, q], (e * b[:, q] ** 2).sum(1)); np.add.at(w, f[:, q], (b[:, q] ** 2).sum())
        v = v - vn * (np.where(thin, 0, a / np.maximum(w, 1e-9)) * .9)[:, None]; g = v - st; l = np.linalg.norm(g, axis=1); v = st + g * np.minimum(1, most / np.maximum(l, 1e-9))[:, None]
    i = 0
    for k in range(len(L.v)): m = len(L.v[k]); L.v[k] = v[i:i + m]; i += m
if __name__ == '__main__':
    for lv in sys.argv[1:] or list(SPEC):
        L = Level(); USED[:] = False
        for op, *a in SPEC[lv]:
            kw = a.pop() if a and isinstance(a[-1], dict) else {}; a = [x.split() if isinstance(x, str) and not (i == 0 and op in ('join', 'chain', 'hull')) else x for i, x in enumerate(a)]; kw.update({k: kw[k].split() for k in ('also',) if k in kw}); globals()[op](L, *a, **kw)
        miss = sorted({PN[p] for p in fp[~USED]}); print('not named in far.json:', miss) if miss else None; tuck(L) if lv[0] == 's' else None; L.save(O / f'geo_{lv}.npz')
