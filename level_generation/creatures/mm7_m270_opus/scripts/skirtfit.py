"""Fits the 48 skirt joints to the solved cloth on the game's own mail points and weights, frame by frame (Gauss-Newton): near the cloth, its small shape (edges), no triangle stretched past LIM against the stand, nothing nearer to a
leg than KEEP, calm in time. weights(): the weights themselves are solved from many frames of the cloth (four per point, sums 1), so that the folds open where the cloth opens them. Used by clips.py through mailskirt.fit."""
import os
from multiprocessing import get_context
import numpy as np
from scipy.optimize import nnls
from scipy.ndimage import gaussian_filter1d as gf
N, K, NC, NR = 60, 10, 12, 4
class Model:
    def __init__(s, G, W, tri, SJ, PEL, BR, Bp, like=None):
        """G: 600 points at rest; W: 600 x 49 (pelvis, then the 48 joints)"""
        s.G, s.W, s.F, s.SJ, s.PEL, s.BR, s.Bp = G, W, tri, SJ, PEL, BR, Bp; e = G[tri[:, 1:]] - G[tri[:, :1]]; q, r = np.linalg.qr(e.transpose(0, 2, 1)); s.Di = np.linalg.inv(r); s.a = np.linalg.norm(np.cross(e[:, 0], e[:, 1]), axis=1) / 2; s.sa = np.sqrt(s.a / s.a.mean()); g = np.arange(600).reshape(N, K); s.E = np.concatenate([np.stack([g, np.roll(g, -1, 0)], -1).reshape(-1, 2), np.stack([g[:, :-1], g[:, 1:]], -1).reshape(-1, 2)]); s.like = like; s.LIM, s.KEEP = 1.30, .016; s.FLOOR = np.full(600, .008)
    def sv(s, S):
        e = S[s.F[:, 1:]] - S[s.F[:, :1]]; M = np.einsum('tkd,tkc->tdc', e, s.Di); U, q, V = np.linalg.svd(M, full_matrices=False); return q[:, 0], U[:, :, 0], V[:, 0]
    def skin(s, A, T, Ap, Tp): return np.einsum('vj,jab,vb->va', s.W[:, 1:], A, s.G, optimize=True) + s.W[:, 1:] @ T + s.W[:, :1] * (s.G @ Ap.T + Tp)
def rot(w): t = np.linalg.norm(w, axis=-1)[..., None, None] + 1e-12; k = np.zeros(w.shape[:-1] + (3, 3)); k[..., 0, 1], k[..., 0, 2], k[..., 1, 0], k[..., 1, 2], k[..., 2, 0], k[..., 2, 1] = -w[..., 2], w[..., 1], w[..., 2], -w[..., 0], -w[..., 1], w[..., 0]; return np.eye(3) + np.sin(t) / t * k + (1 - np.cos(t)) / t ** 2 * k @ k
def logm(R): c = np.clip((np.trace(R, axis1=-2, axis2=-1) - 1) / 2, -1, 1); t = np.arccos(c); return np.stack([R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]], -1) * (t / np.maximum(2 * np.sin(t), 1e-6))[..., None]
def start(m, X, Ap, Tp):
    A = np.zeros((48, 3, 3)); T = np.zeros((48, 3))
    for j in range(48):
        w = m.W[:, j + 1]; k = np.nonzero(w > .05)[0]; w = w[k] / w[k].sum(); ca, cb = w @ m.G[k], w @ X[k]; H = np.einsum('i,ik,il->kl', w, X[k] - cb, m.G[k] - ca) + 2e-3 * Ap; U, _, V = np.linalg.svd(H); U[:, 2] *= np.sign(np.linalg.det(U @ V)); A[j] = U @ V; T[j] = cb - A[j] @ ca
    return A, T
def solve_frame(m, X, Ap, Tp, cap, A, T, near=None, it=8, calm=.6, turn=None):
    """one frame; near: wanted points from the frames on both sides"""
    W = m.W[:, 1:]; like = np.repeat(Ap[None], 48, 0) if m.like is None else Ap @ m.like; use = [np.nonzero(W[:, j] > 0)[0] for j in range(48)]; base = m.W[:, :1] * (m.G @ Ap.T + Tp)
    for _ in range(it):
        Q = np.einsum('jab,vb->jva', A, m.G) + T[:, None]; S = np.einsum('vj,jva->va', W, Q) + base; J = np.zeros((600, 3, 288)); cen = np.einsum('vj,jva->ja', W, Q) / W.sum(0)[:, None]
        for j in range(48):
            k = use[j]; w = W[k, j]; d = Q[j, k] - cen[j]; c = j * 6; J[k, 0, c + 1], J[k, 0, c + 2], J[k, 1, c], J[k, 1, c + 2], J[k, 2, c], J[k, 2, c + 1] = w * d[:, 2], -w * d[:, 1], -w * d[:, 2], w * d[:, 0], w * d[:, 1], -w * d[:, 0]
            for a in range(3): J[k, a, c + 3 + a] = w
        J1 = J.reshape(1800, 288); H = J1.T @ J1 * (1 / .03 ** 2); b = J1.T @ (X - S).ravel() / .03 ** 2; e0, e1 = m.E.T; Je = (J[e1] - J[e0]).reshape(-1, 288); r = ((X[e1] - X[e0]) - (S[e1] - S[e0])).ravel(); H += Je.T @ Je / .018 ** 2; b += Je.T @ r / .018 ** 2
        if near is not None: H += J1.T @ J1 * (calm / .03 ** 2); b += J1.T @ (near - S).ravel() * calm / .03 ** 2
        sg, u, v = m.sv(S); k = np.nonzero(sg > m.LIM - .03)[0]
        if len(k): c = np.einsum('tkc,tc->tk', m.Di[k], v[k]); c = np.c_[-c.sum(1), c]; Jt = np.einsum('tk,ta,tkaz->tz', c, u[k], J[m.F[k]], optimize=True) * (20 * m.sa[k])[:, None]; r = (m.LIM - sg[k]) * 20 * m.sa[k]; H += Jt.T @ Jt; b += Jt.T @ r
        P_ = np.concatenate([S, (S[m.E[:, 0]] + S[m.E[:, 1]]) / 2]); a, ra, bb, rb = cap[:, None, :3], cap[:, None, 3], cap[:, None, 4:7], cap[:, None, 7]; ab = bb - a; t = np.clip(((P_ - a) * ab).sum(2) / (ab * ab).sum(2), 0, 1); d = P_ - a - ab * t[..., None]; l = np.linalg.norm(d, axis=2); g = l - (ra + (rb - ra) * t) - m.KEEP; i, q = np.nonzero(g < 0); top = np.r_[np.arange(600) % K, m.E.min(1) % K]; ok = top[q] > 0; i, q = i[ok], q[ok]
        if len(i): n = d[i, q] / l[i, q][:, None]; Jp = np.where((q < 600)[:, None, None], J[np.minimum(q, 599)], 0); e = np.maximum(q - 600, 0); Jp = np.where((q >= 600)[:, None, None], (J[m.E[e, 0]] + J[m.E[e, 1]]) / 2, Jp); Jc = np.einsum('ia,iaz->iz', n, Jp) / .006; H += Jc.T @ Jc; b += Jc.T @ (-g[i, q] / .006)
        k = np.nonzero(P_[:600, 2] < m.FLOOR)[0]
        if len(k): Jf = J[k, 2] / .006; H += Jf.T @ Jf; b += Jf.T @ ((m.FLOOR[k] - S[k, 2]) / .006)
        lo = logm(A @ like.transpose(0, 2, 1)); D = np.tile(np.r_[np.full(3, 9.), np.full(3, 30.)], 48); H[np.diag_indices(288)] += D; ro = (np.arange(48)[:, None] * 6 + np.arange(3)).ravel(); H[ro, ro] += 2.; b[ro] -= 2. * lo.ravel()
        if turn is not None: H[ro, ro] += TURN; b[ro] -= TURN * logm(A @ turn.transpose(0, 2, 1)).ravel()          # the turns too go evenly from frame to frame: the game blends between them
        x = np.linalg.solve(H, b).reshape(48, 6); f = np.maximum(1, np.abs(x[:, :3]).max(1) / .5)[:, None]; w, tau = x[:, :3] / f, x[:, 3:]; Rn = rot(w); A = Rn @ A; T = np.einsum('jab,jb->ja', Rn, T - cen) + cen + tau
    return A, T, m.skin(A, T, Ap, Tp)
G_ = {}; TURN = 150.
def _one(a): i, A, T, near, it, turn = a; m, X, Ap, Tp, cap = (G_[k] for k in ('m', 'X', 'Ap', 'Tp', 'cap')); return solve_frame(m, X[i], Ap[i], Tp[i], cap[i], *(start(m, X[i], Ap[i], Tp[i]) if A is None else (A, T)), near, it, turn=turn)
def solve(m, X, Ap, Tp, cap, loop, sweeps=3, procs=8, tell=True, init=None, even=False):
    """all frames of a clip; -> joint turns and shifts, skinned points"""
    G_.update(m=m, X=X, Ap=Ap, Tp=Tp, cap=cap); n = len(X); A = [None] * n if init is None else init[0]; T = [None] * n if init is None else init[1]; near = [None] * n; turn = [None] * n
    def mid(A):
        Z = np.concatenate([A[:1], A, A[-1:]]); U, _, V = np.linalg.svd(Z[:-2] + Z[1:-1] + Z[2:]); U[..., 2] *= np.sign(np.linalg.det(U @ V))[..., None]; return U @ V
    if even and init is not None: turn = mid(np.asarray(A))
    with get_context('fork').Pool(procs) as po:
        for k in range(sweeps):
            o = po.map(_one, [(i, A[i], T[i], near[i], 10 if k == 0 and init is None else 5, turn[i]) for i in range(n)], chunksize=max(1, n // procs // 4)); A, T, S = (np.array([x[z] for x in o]) for z in range(3)); Z = np.concatenate([S[-4:-1], S, S[1:4]]) if loop else np.concatenate([S[:1]] * 3 + [S] + [S[-1:]] * 3); near = gf(Z, 1.1, axis=0)[3:-3]          # calm in time
            if even: turn = mid(A)
            if tell: q = np.array([m.sv(x)[0] for x in S]); f = lambda l: (m.a * (q > l)).sum(1).max() / m.a.sum() * 100; print(f'   fit {k}: off the cloth mm mean {np.linalg.norm(S - X, axis=2).mean() * 1000:.1f}, 95 % {np.percentile(np.linalg.norm(S - X, axis=2), 95) * 1000:.0f}; stretched >1.5: {f(1.5):.1f} %, >2: {f(2.):.2f} %, most {q.max():.2f}', flush=True)
    return A, T, S
def weights(m, sets, ring=2):
    """new weights of the mail from (X, A, T, Ap, Tp) of many frames"""
    X = np.concatenate([s[0] for s in sets]); A = np.concatenate([np.concatenate([s[3][:, None], s[1]], 1) for s in sets]); T = np.concatenate([np.concatenate([s[4][:, None], s[2]], 1) for s in sets]); W = m.W.copy(); nb = [[] for _ in range(600)]; [(nb[a].append(b), nb[b].append(a)) for a, b in m.E]; S = np.einsum('vj,fjab,vb->fva', W, A, m.G, optimize=True) + np.einsum('vj,fja->fva', W, T, optimize=True); RT = np.array([.10, .37, .64, .90])
    for sweep in range(4):
        for v in np.random.default_rng(sweep).permutation(600):
            c, r = divmod(v, K)
            if r == 0: continue
            q = c / 5.; cs = sorted({int(np.floor(q)) % NC, (int(np.floor(q)) + 1) % NC, int(round(q + .5001 * (1 if q % 1 >= .5 else -1))) % NC}); u = r / (K - 1); rs = [k for k in range(NR) if abs(RT[k] - u) < .33]; cd = np.array(([0] if u < .37 else []) + [1 + a * NR + b for a in cs for b in rs]); B = np.einsum('fjab,b->fja', A[:, cd], m.G[v]) + T[:, cd]; tg = X[:, v]; M_ = B.transpose(0, 2, 1).reshape(-1, len(cd)); nn = nb[v]; te = np.mean([S[:, x] + X[:, v] - X[:, x] for x in nn], 0); y = (tg + 2.8 * te) / 3.8; H = M_.T @ M_; g = M_.T @ y.ravel(); s = H.trace() / len(cd); w0 = np.mean([W[x][cd] for x in nn], 0); mu = s * 2e-4
            def fit(k): Hk = H[np.ix_(k, k)] + mu * np.eye(len(k)) + 10 * s; L = np.linalg.cholesky(Hk); return nnls(L.T, np.linalg.solve(L, g[k] + mu * w0[k] + 10 * s))[0]
            k = np.arange(len(cd)); w = fit(k); k = np.sort(np.argsort(-w)[:4]); w = fit(k); w = np.where(w < .015, 0, w); w /= w.sum(); W[v] = 0; W[v, cd[k]] = w; S[:, v] = np.einsum('fja,j->fa', B[:, k], w)
    return W
