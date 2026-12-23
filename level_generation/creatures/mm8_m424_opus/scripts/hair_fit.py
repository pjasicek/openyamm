"""Hair against the clothes, solved for a whole clip at once: Gauss-Newton over the nine hair joints in all frames, with an analytic Jacobian.
Every point of the hair stays GAP outside vest, lapels, collar and shoulder caps; the joints bend as little as they can, evenly along the chain, across the
three chains and over time. The start is the hair's own set carried by the head, trailing its turn by LAG seconds: the chains simulated one by one (hang) tear
apart in a fast turn. Used by clips.py where its quick way (lie) leaves a dip. fit(g, R, p, ends) -> R; ends: the first and last frame keep their pose."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.ndimage import gaussian_filter1d
def samples(t, m): b = np.array([(i, k, m - i - k) for i in range(m + 1) for k in range(m + 1 - i)]) / m; return np.repeat(t, len(b)), np.tile(b, (len(t), 1))
def fit(g, R, p, ends=True, gap=.0045, its=60, wb=.8, wt=.8, wc=.8, w0=.2, lag=.035, sheet=20, say=print):
    NM = [str(x) for x in g['names']]; PN = np.array([str(x) for x in g['parts']]); V, W, F = g['v'], g['w'], g['f']; FP = PN[g['part']][F[:, 0]]; par = g['parent']; BR, Bp = g['R'], g['pos']; n = len(R)
    ch = [[NM.index(f'Hair{c}{i}') for i in (1, 2, 3)] for c in 'LBR']; HJ = sum(ch, []); c0 = V[F].mean(1); nf = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    hd = NM.index('B_Head'); q = R[:, hd] @ BR[hd].T; om = np.zeros((n, 3)); om[1:-1] = Ro.from_matrix(q[2:] @ q[:-2].transpose(0, 2, 1)).as_rotvec() * 15; om = gaussian_filter1d(om, 1.5, axis=0, mode='nearest'); R = R.copy()
    if ends: om *= np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / 5)[:, None]
    for a in ch:
        for k, i in enumerate(a): R[1:-1, i] = (Ro.from_rotvec(-om * lag * (.6, 1.0, 1.3)[k]).as_matrix() @ q @ BR[i])[1:-1]
    def rigid(R, p): A = R @ BR.transpose(0, 2, 1); return A, p - np.einsum('fjab,jb->fja', A, Bp)
    A0, t0 = rigid(R, p); groups = []
    for names in (('Vest',), ('Lapel', 'Collar'), ('Cap.L', 'Cap.R')):
        cap = names[0][:3] == 'Cap'; s = np.any([FP == x if not cap else np.char.startswith(FP, x) for x in names], 0) & (c0[:, 2] > 1.30); o = c0 - np.c_[c0[:, 0] * .5, np.full(len(c0), -.02), c0[:, 2] - .08]
        if cap:
            for x in names: q = np.char.startswith(FP, x); o[q] = c0[q] - (c0[q].mean(0) - [0, 0, .03])
        else: s &= c0[:, 1] > -.10
        T, B = samples(np.nonzero(s & ((nf * o).sum(1) > 0))[0], 5); u, k = np.unique(F[T], return_inverse=True); groups.append((u, k.reshape(-1, 3), B))
    C = []                                                     # per frame and garment: tree, points, normals
    for f in range(n):
        L = []
        for u, k, B in groups: X = np.einsum('vj,jab,vb->va', W[u], A0[f], V[u], optimize=True) + W[u] @ t0[f]; q = X[k]; m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); x = np.einsum('sc,scd->sd', B, q); L.append((cKDTree(x), x, m / np.maximum(np.linalg.norm(m, axis=1), 1e-12)[:, None]))
        C.append(L)
    T, B = samples(np.nonzero((FP == 'Hair') & (c0[:, 2] < 1.60))[0], 4); h = np.einsum('sc,scd->sd', B, V[F[T]]); w = np.einsum('sc,scj->sj', B, W[F[T]]); key = np.unique(np.round(h / .004), axis=0, return_index=True)[1]; h, w = h[key], w[key]; rest = [j for j in range(len(NM)) if j not in HJ]
    loc = {j: BR[par[j]].T @ (Bp[j] - Bp[par[j]]) for j in HJ}; hl = np.stack([(h - Bp[j]) @ BR[j] for j in HJ], 1); wh = w[:, HJ]; fix = np.einsum('sj,fjab,sb->fsa', w[:, rest], A0[:, rest], h, optimize=True) + np.einsum('sj,fja->fsa', w[:, rest], t0[:, rest])
    Rb = R[:, HJ]; U = np.repeat(np.eye(3)[None], n * 9, 0).reshape(n, 9, 3, 3); NV = n * 27; vi = lambda f, j: f * 27 + j * 3
    def place(U):
        Q = U @ Rb; pj = np.empty((n, 9, 3))
        for a in range(3):
            pj[:, a * 3] = p[:, HJ[a * 3]]
            for k in (1, 2): j = a * 3 + k; pj[:, j] = pj[:, j - 1] + Q[:, j - 1] @ loc[HJ[j]]
        return Q, pj, np.einsum('fjab,sjb->fsja', Q, hl)      # the last: each point about each joint, turned
    rows = []                                                  # the ties, linear in the rotation vectors: (weight, plus, minus)
    for f in range(n):
        for a in range(3):
            for k in range(3):
                j = a * 3 + k; rows.append((wb if k else w0, vi(f, j), vi(f, j - 1) if k else None))
                if a < 2: rows.append((wc, vi(f, j), vi(f, j + 3)))
                if f: rows.append((wt, vi(f, j), vi(f - 1, j)))
                if 0 < f < n - 1: rows.append((wt * .8, vi(f, j), (vi(f - 1, j), vi(f + 1, j))))
    ri, ci, va = [], [], []
    for r, (w_, a, b) in enumerate(rows):
        for d in range(3):
            q = [(a, 1.)] + ([] if b is None else [(b, -1.)] if not isinstance(b, tuple) else [(b[0], -.5), (b[1], -.5)])
            for c, s in q: ri.append(r * 3 + d); ci.append(c + d); va.append(w_ * s)
    S = sparse.csr_matrix((va, (ri, ci)), shape=(len(rows) * 3, NV)); free = np.ones(NV, bool)
    if ends: free[:27] = free[-27:] = False
    Z = sparse.kron(sparse.eye(n), sparse.kron(np.ones((3, 1)), sparse.eye(9))).tocsc(); fz = np.ones(n * 9, bool)      # first the hair turns as one sheet: the same for the three chains
    if ends: fz[:9] = fz[-9:] = False
    best = (9e9, U); hist = []
    for it in range(its):
        Q, pj, arm = place(U); H = fix + np.einsum('sj,fsja->fsa', wh, arm + pj[:, None]); g_ = np.zeros(NV); HS = np.zeros((n, 27, 27)); deep = np.zeros(n)
        for f in range(n):
            for tr, x, m in C[f]:
                d, j = tr.query(H[f], distance_upper_bound=.045); k = np.nonzero(np.isfinite(d))[0]; e = H[f, k] - x[j[k]]; N = m[j[k]]; s = (e * N).sum(1); la = np.sqrt(np.maximum((e * e).sum(1) - s * s, 0)); fade = np.clip((.014 - la) / .006, 0, 1); r = (gap - s) * fade; b = r > 0
                if not b.any(): continue
                k, N, r, s, fd = k[b], N[b], r[b], s[b], fade[b]; deep[f] = max(deep[f], float(r.max())); J = np.zeros((len(k), 27))
                for a in range(3):
                    tail = np.zeros((len(k), 3))
                    for q in (2, 1, 0): jn = a * 3 + q; lever = wh[k, jn][:, None] * arm[f, k, jn] + (tail if q == 2 else wh[k, jn + 1:a * 3 + 3].sum(1)[:, None] * (pj[f, jn + 1] - pj[f, jn])); J[:, jn * 3:jn * 3 + 3] = np.cross(lever, N)      # d(H.N) = turn . (lever x N)
                J *= fd[:, None]; wg = 1 + np.minimum(r / .004, 3); HS[f] += (J * wg[:, None]).T @ J; g_[f * 27:f * 27 + 27] += (J * wg[:, None]).T @ r
        y = Ro.from_matrix(U.reshape(-1, 3, 3)).as_rotvec().ravel(); cost = deep.max(); hist.append(round(float(1000 * cost), 1)); tot = np.maximum(deep - .0025, 0).sum()
        if it > sheet + 5 and tot < best[0] - 1e-6: best = (tot, U.copy(), it)
        dx = np.zeros(NV); k_ = 60. if it < sheet + 8 else 150. if it < sheet + 16 else 400. if it < sheet + 26 else 1000.; A = sparse.block_diag(list(HS * k_ * k_ / 100)).tocsc() + S.T @ S + sparse.identity(NV) * .0006; rhs = g_ * k_ * k_ / 100 - S.T @ (S @ y)
        if it < sheet: M = (Z.T @ A @ Z).tocsc(); q = np.zeros(n * 9); q[fz] = spsolve(M[fz][:, fz], (Z.T @ rhs)[fz]); dx = Z @ q
        else: dx[free] = spsolve(A.tocsc()[free][:, free], rhs[free])
        dx = dx.reshape(-1, 3); l = np.linalg.norm(dx, axis=1, keepdims=True); dx *= np.minimum(1, .15 / np.maximum(l, 1e-9)) * (.8 if it < its - 14 else .5)
        U = (Ro.from_rotvec(dx).as_matrix() @ U.reshape(-1, 3, 3)).reshape(n, 9, 3, 3)
    U = best[1]; Q, _, _ = place(U); R = R.copy(); R[:, HJ] = Q; y = Ro.from_matrix(U.reshape(-1, 3, 3)).as_rotvec().reshape(n, 9, 3); st = np.linalg.norm(np.diff(y, axis=0), axis=2)
    say('hair_fit: deepest below the gap, mm, per step', hist[::6], 'kept step', best[2], 'sum over', round(1000 * best[0], 2), 'turned at most deg', round(np.degrees(np.linalg.norm(y, axis=2).max())), 'per frame', round(np.degrees(st.max()))); return R
