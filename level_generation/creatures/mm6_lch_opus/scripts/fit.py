"""fit.py: a far level picks its corners from the vertices of LOD0, so every rounded part lies inside the real one and shrinks (boots, cuffs, soles, wings). fit() moves the corners until the
coarse faces lie half outside, half inside the real surface: least squares between points on both surfaces, the normal part of the distance full, the sideways part only at open edges."""
import numpy as np
from scipy.spatial import cKDTree
unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
def sample(V, F, step=.008, seed=0):
    T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(n, axis=1) / 2; r = np.random.default_rng(seed); m = max(60, min(900, int(A.sum() / step ** 2))); i = r.choice(len(F), m, p=A / A.sum()); u, v = r.random(m), r.random(m); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]
    return (T[i] * np.stack([1 - u - v, u, v], 1)[..., None]).sum(1), unit(n[i]), A.sum() / m
def closest(Q, N, V, F, agree=0.):
    """per point: nearest place on the faces that look the same way -> (distance, face, barycentric). Of many faces only the 24 with the nearest middles are tried."""
    T = V[F]; fn = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); K = min(24, len(F)); C = np.broadcast_to(np.arange(len(F)), (len(Q), len(F))) if K == len(F) else cKDTree(T.mean(1)).query(Q, K)[1]; T = T[C]      # points x K x 3 x 3
    A, e1, e2 = T[:, :, 0], T[:, :, 1] - T[:, :, 0], T[:, :, 2] - T[:, :, 0]; d = Q[:, None] - A; dot = lambda x, y: (x * y).sum(-1); a, b, c, p, q = dot(e1, e1), dot(e1, e2), dot(e2, e2), dot(d, e1), dot(d, e2); de = a * c - b * b + 1e-18; s, t = (c * p - b * q) / de, (a * q - b * p) / de; inside = (s >= 0) & (t >= 0) & (s + t <= 1); W = np.stack([1 - s - t, s, t], 2); D = np.where(inside, np.linalg.norm(d - s[..., None] * e1 - t[..., None] * e2, axis=2), np.inf)
    for i, j in ((0, 1), (1, 2), (2, 0)):
        E = T[:, :, j] - T[:, :, i]; r = Q[:, None] - T[:, :, i]; k = np.clip(dot(r, E) / (dot(E, E) + 1e-18), 0, 1); x = np.linalg.norm(r - k[..., None] * E, axis=2); m = x < D; D = np.where(m, x, D); w = np.zeros(W.shape); w[..., i] = 1 - k; w[..., j] = k; W = np.where(m[..., None], w, W)
    D = D + np.where((N[:, None] * fn[C]).sum(2) > agree, 0, .5); f = D.argmin(1); r = np.arange(len(Q)); return D[r, f], C[r, f], W[r, f]
def fit(V, F, V0, F0, rounds=8, keep=.15, limit=.035, side=.25):
    """V, F the coarse part (welded), V0, F0 the real one; returns the moved V"""
    V = V.astype(float).copy(); start = V.copy(); P0, N0, a0 = sample(V0, F0); n = len(V); used = np.unique(F); e = {}
    for t in F:
        for i in range(3): k = tuple(sorted((t[i], t[(i + 1) % 3]))); e[k] = e.get(k, 0) + 1
    rim = np.zeros(n, bool); rim[[v for k, c in e.items() if c == 1 for v in k]] = True
    for r in range(rounds):
        d, f, w = closest(P0, N0, V, F); ok = d < .06; fn = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); H = np.zeros((3 * n, 3 * n)); g = np.zeros(3 * n)
        P1, N1, a1 = sample(V, F, seed=r + 1); d1, f1, w1 = closest(P1, N1, V0, F0); ok1 = d1 < .06; q1 = (w1[..., None] * V0[F0[f1]]).sum(1); d2, f2, w2 = closest(P1, N1, V, F, .5)
        for goal, nn, ff, ww, k, a in ((P0, fn[f], f, w, ok, a0), (q1, N1, f2, w2, ok1, a1)):
            res = goal - (ww[..., None] * V[F[ff]]).sum(1); border = (np.where(rim[F[ff]], ww, 0).sum(1) > .98); M = nn[:, :, None] * nn[:, None, :] + np.eye(3) * np.where(border, side, .02)[:, None, None]; c = a * k
            VI = (3 * F[ff][:, :, None] + np.arange(3)).reshape(len(ff), 9); bb = ((M @ res[..., None])[:, None, :, 0] * ww[:, :, None] * c[:, None, None]).reshape(len(ff), 9); g += np.bincount(VI.ravel(), bb.ravel(), 3 * n)
            m9 = np.einsum('si,sj,sxy,s->sixjy', ww, ww, M, c).reshape(len(ff), 81); H += np.bincount((VI[:, :, None] * 3 * n + VI[:, None, :]).ravel(), m9.ravel(), 9 * n * n).reshape(3 * n, 3 * n)
        diag = np.trace(H) / (3 * len(used)); H += np.eye(3 * n) * diag * keep; g += (diag * keep * .3 * (start - V)).ravel(); V += np.linalg.solve(H, g).reshape(-1, 3) * .8; mv = V - start; l = np.linalg.norm(mv, axis=1); V = start + mv * np.minimum(1, limit / np.maximum(l, 1e-9))[:, None]
    return V
