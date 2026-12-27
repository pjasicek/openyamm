"""The border between the bare arm and the dark lining inside the armhole: it ran along coarse triangles as a zigzag, which showed as torn skin once the arm was raised. The border's points slide along the skin to an even curve and
their weights are evened along it; the row beside them follows. Triangles, UVs and materials stay."""
import numpy as np, scipy.sparse as sp
from scipy.spatial import cKDTree
import fast
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def loops(V, F, skin, lining):
    """keys of the points and, per side, the border's points on the shoulder with their neighbours along it"""
    key = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel(); E = lambda m: set(map(tuple, np.sort(np.concatenate([key[F[m]][:, [0, 1]], key[F[m]][:, [1, 2]], key[F[m]][:, [2, 0]]]), 1))); return key, np.array(sorted(E(skin & lining) & E(skin & ~lining)))
def even(Q, F, W, skin, lining, arm, n=60, most=.030):
    key, e = loops(Q, F, skin, lining); m = key.max() + 1; U = np.zeros((m, 3)); U[key] = Q; w = np.zeros((m, W.shape[1])); w[key] = W; e = e[(U[e][:, :, 2].min(1) > 1.15) & (U[e][:, :, 2].max(1) < 1.55) & (U[e][:, :, 0].max(1) < -.105)]; b = np.unique(e); deg = np.bincount(e.ravel(), minlength=m)      # his right arm with the staff; on the hanging left arm the same step folds the skin
    A = sp.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)); go = b[deg[b] == 2]; X = U.copy(); x = w.copy()
    for i in range(n):
        for f in (.55, -.40): X[go] += f * (A[go] @ X / 2 - X[go])          # evens the curve without drawing it together
        a_ = np.where(U[go][:, :1] < 0, arm[:1], arm[1:]); X[go] -= np.maximum(((X[go] - U[go]) * a_).sum(1) - .001, 0)[:, None] * a_          # only towards the body: outwards the lining would come out from under the vest
        if i < 30: x[go] += .5 * (A[go] @ x / 2 - x[go])
    for side in (go,):      # one set of four joints for the whole border: the engine takes no more, and points that drop different ones would step
        o = np.argsort(-x[side].sum(0))[4:]; t = x[side]; t[:, o] = 0; x[side] = t / t.sum(1)[:, None]
    d = X[go] - U[go]; l = np.linalg.norm(d, axis=1); X[go] = U[go] + d * np.minimum(1, most / np.maximum(l, 1e-9))[:, None]; fs = F[skin]; mv = np.zeros((m, 3)); mv[go] = X[go] - U[go]; f = key[fs]; q = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); q = np.concatenate([q, q[:, ::-1]]); L = sp.csr_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), (m, m)); L = sp.diags(1 / np.maximum(np.asarray(L.sum(1)).ravel(), 1e-9)) @ L; near = np.flatnonzero(np.asarray((L[:, go] > 0).sum(1)).ravel() > 0); near = np.setdiff1d(near, b); mv[near] = (L[near] @ mv) * .8
    k = np.union1d(go, near); P = U.copy(); tn = lambda V_: (lambda c: c / np.maximum(np.linalg.norm(c, axis=1), 1e-12)[:, None])(np.cross(V_[f[:, 1]] - V_[f[:, 0]], V_[f[:, 2]] - V_[f[:, 0]])); n0 = tn(U)
    for _ in range(12):      # no triangle turns over
        bad = (tn(U + mv) * n0).sum(1) < .35
        if not bad.any(): break
        mv[np.unique(f[bad])] *= .75
    P[k] += mv[k]; dd, h = fast.nearest(P[k], Q, fs, .05); T = Q[fs[h]]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None]; P[k] -= nn * dd[:, None]; o = Q.copy(); s = np.isin(key, k) & np.isin(np.arange(len(Q)), np.unique(fs)); o[s] = P[key[s]]; r = W.copy(); s2 = np.isin(key, go) & np.isin(np.arange(len(Q)), np.unique(fs)); r[s2] = x[key[s2]]; r[r < .004] = 0; r /= r.sum(1)[:, None]; print('armhole border: points', len(go), 'moved up to mm', (np.linalg.norm(P[go] - U[go], axis=1).max() * 1000).round(1)); return o, r
def cloth(Q, F, W, top, rim, n=14, r=.055):
    """the vest's weights near the armhole's edge change evenly along it, so that its front edge does not fold when the arm goes forward"""
    key = np.unique(Q.round(5), axis=0, return_inverse=True)[1].ravel(); m = key.max() + 1; f = key[F[top[F].all(1)]]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)); A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1e-9)) @ A
    w = np.zeros((m, W.shape[1])); w[key[top]] = W[top]; U = np.zeros((m, 3)); U[key] = Q; k = ss(r, r * .4, cKDTree(Q[rim]).query(U)[0]) * (np.bincount(f.ravel(), minlength=m) > 0)
    for _ in range(n): w += .6 * k[:, None] * (A @ w - w)
    o = W.copy(); o[top] = w[key[top]]; o[o < .004] = 0; return o / o.sum(1)[:, None]
def shade(col, nb, pos, skin, lining, own, r=.016, rn=.050):
    """body set: the bare arm darkens softly into the lining along that border (under the vest at rest), so that no corner of a triangle stands out light against the dark; the normal map, baked against the vest's edge there, fades to flat, else it shows as a pale line when the arm comes forward"""
    t = skin & (np.abs(pos[..., 0]) > .12) & (np.abs(pos[..., 0]) < .34) & (pos[..., 2] > 1.25) & (pos[..., 2] < 1.55); g = np.flatnonzero((t & own).ravel()); g = g[np.random.default_rng(3).permutation(len(g))[:len(g) // 6]]; Lw = np.array([.3, .6, .1]); lum = col.reshape(-1, 3)[g] @ Lw; tr = cKDTree(pos.reshape(-1, 3)[g])      # thin pale strips left by the painting's projection: trimmed against the median of 2 cm around
    md = np.median(lum[tr.query(pos[t], 160, workers=6)[1]], axis=1); l_ = col[t] @ Lw; f_ = np.clip(l_ / np.maximum(md, 1e-4), .90, 1.04) * md / np.maximum(l_, 1e-4); col[t] *= f_[:, None]; print('shoulder strips trimmed', int((f_ < .95).sum()), 'texels')
    b = lining & own & (np.abs(pos[..., 0]) > .10) & (pos[..., 2] > 1.10); s = skin & (np.abs(pos[..., 0]) > .125) & (pos[..., 2] > 1.10) & (pos[..., 2] < 1.55); d = cKDTree(pos[b][::2]).query(pos[s], distance_upper_bound=rn, workers=6)[0]; kn = ss(rn, rn * .6, np.minimum(d, rn))[:, None]; q = nb[s] * (1 - kn) + np.array([0, 0, 1.]) * kn; nb[s] = q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]; nb[b] = [0, 0, 1]; k = ss(r, r * .12, np.minimum(d, r))[:, None]; dark = np.median(col[b], 0); c = col[s]; col[s] = c * (1 - .93 * k) + dark * .93 * k; print('armhole shadow', int((k > .01).sum()), 'texels')
