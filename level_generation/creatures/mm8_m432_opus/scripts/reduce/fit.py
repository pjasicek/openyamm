"""fit.py: moves the vertices of a coarse part onto the detailed surface (least squares over sample points), so that the outline keeps its size: a collapse that only keeps LOD0 vertices cuts every corner."""
import numpy as np; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix, diags; from scipy.sparse.linalg import splu
un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
def closest(p, a, b, c):
    """barycentric place on each of the k candidate triangles, distance"""
    ab, ac, ap = b - a, c - a, p[:, None] - a; d1, d2 = (ab * ap).sum(-1), (ac * ap).sum(-1); bp, cp = p[:, None] - b, p[:, None] - c; d3, d4, d5, d6 = (ab * bp).sum(-1), (ac * bp).sum(-1), (ab * cp).sum(-1), (ac * cp).sum(-1); va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2; s = va + vb + vc; s = np.where(abs(s) < 1e-30, 1e-30, s); v, w = vb / s, vc / s; B = np.stack([1 - v - w, v, w], -1); dv = lambda x, y: np.clip(x / np.where(y == 0, 1e-30, y), 0, 1)
    tb, tc, t = dv(d1, d1 - d3), dv(d2, d2 - d6), dv(d4 - d3, (d4 - d3) + (d5 - d6)); o = np.zeros_like(v)
    for m, x in ((((va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0)), (o, 1 - t, t)), (((vb <= 0) & (d2 >= 0) & (d6 <= 0)), (1 - tc, o, tc)), (((vc <= 0) & (d1 >= 0) & (d3 <= 0)), (1 - tb, tb, o)), (((d6 >= 0) & (d5 <= d6)), (o, o, o + 1)), (((d3 >= 0) & (d4 <= d3)), (o, o + 1, o)), (((d1 <= 0) & (d2 <= 0)), (o + 1, o, o))): B = np.where(m[..., None], np.stack(x, -1), B)
    q = B[..., :1] * a + B[..., 1:2] * b + B[..., 2:] * c; return B, np.linalg.norm(p[:, None] - q, axis=-1)
def fit(X, F, T0, n=6000, rounds=6, stiff=.15, cap=.03, seed=0):
    """X: vertices, F: coarse faces of one part, T0: detailed triangles (m,3,3) of the same part -> new places of the used vertices (dict arrays u, Y)"""
    u, L = np.unique(np.round(X[F.ravel()], 6), axis=0, return_inverse=True); L = L.reshape(-1, 3); x0 = u.copy(); x = u.copy(); r = np.random.default_rng(seed); c = np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0]); ar = np.linalg.norm(c, axis=1); N = un(c); k = r.choice(len(T0), n, p=ar / ar.sum()); w = r.dirichlet([1, 1, 1], n); P = (T0[k] * w[..., None]).sum(1); N = N[k]
    e = np.sort(L[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); e = np.unique(e, axis=0); m = len(u); G = coo_matrix((np.r_[np.ones(len(e)), -np.ones(len(e))], (np.r_[np.arange(len(e)), np.arange(len(e))], np.r_[e[:, 0], e[:, 1]])), shape=(len(e), m)).tocsr(); d0 = None
    for _ in range(rounds):
        t = x[L]; f = un(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); kk = min(24, len(L)); C = cKDTree(np.c_[t.mean(1), f * .02]).query(np.c_[P, N * .02], k=kk)[1].reshape(n, kk); B, d = closest(P, t[C][:, :, 0], t[C][:, :, 1], t[C][:, :, 2]); d = d + np.where((f[C] * N[:, None]).sum(-1) < .1, .05, 0); j = d.argmin(1); a = np.arange(n); ok = d[a, j] < .04; b = B[a, j]; f_ = L[C[a, j]]; d0 = d[a, j][ok].mean() if d0 is None else d0
        A = coo_matrix((b[ok].ravel(), (np.repeat(np.arange(ok.sum()), 3), f_[ok].ravel())), shape=(ok.sum(), m)).tocsr(); s = n / m; H = A.T @ A + diags(np.full(m, .03 * s)) + stiff * s * (G.T @ G); x = x0 + splu(H.tocsc()).solve(A.T @ (P[ok] - A @ x0)); q = x - x0; l = np.linalg.norm(q, axis=1, keepdims=True); x = x0 + q * np.minimum(1, cap / np.maximum(l, 1e-9))
    return x0, x, d0, d[a, j][ok].mean()
