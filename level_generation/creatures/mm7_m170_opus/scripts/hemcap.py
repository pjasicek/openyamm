"""The dark floor inside the robe (it closes the view from below). The old one was a cone fanned from the pleated rim of the lining: in the stride its triangles
came through the pleats as black slivers. New: a smooth disc that stays inside the valleys of the pleats, lower than the top of the lining, so the pocket between them shows only lining."""
from pathlib import Path
import numpy as np
TUNED = Path(__file__).resolve().parents[1] / 'work/hemcap.npz'      # by cap_tune.py: factor on the radius of each disc point, triangles left out
def hemcap(g, z=.20, K=24, shrink=.90, win=.16, ring=1, fac=None, lost=None):
    if fac is None: q = np.load(TUNED) if TUNED.exists() else dict(fac=np.ones(K), lost=[]); fac, lost = q['fac'], set(np.atleast_1d(q['lost']).astype(int).tolist())
    names = [str(x) for x in g['parts']]; V, W, F = g['v'], g['w'], g['f']; fp = g['part'][F[:, 0]]; zh = np.flatnonzero(fp == names.index('ZHem')); use, n = np.unique(F[zh], return_counts=True); apex = use[n.argmax()]; assert n.max() > 20, n.max()
    drop = zh[(F[zh] == apex).any(1)]; sk = F[fp == names.index('Skirt')]
    P = []; Q = []                                           # where the skirt crosses the height z, with weights
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = V[sk[:, i]], V[sk[:, j]]; k = (a[:, 2] - z) * (b[:, 2] - z) < 0; t = ((z - a[k, 2]) / (b[k, 2] - a[k, 2]))[:, None]; P.append(a[k] * (1 - t) + b[k] * t); Q.append(W[sk[k, i]] * (1 - t) + W[sk[k, j]] * t)
    P, Q = np.concatenate(P), np.concatenate(Q); c = (P.min(0) + P.max(0)) / 2; d = P - c; r = np.linalg.norm(d[:, :2], axis=1); an = np.arctan2(d[:, 1], d[:, 0]); A = np.arange(K) * 2 * np.pi / K; v = []; w = []
    for k_, a in enumerate(A): e = np.abs((an - a + np.pi) % (2 * np.pi) - np.pi); k = e < win + np.pi / K; v.append(c + np.array([np.cos(a), np.sin(a), 0]) * r[k].min() * shrink * fac[k_]); u = np.exp(-(e / win) ** 2); w.append((Q * u[:, None]).sum(0) / u.sum())
    v.append(c); w.append(np.mean(w, 0)); v, w = np.array(v), np.array(w); tri = [(K, (i + 1) % K, i) for i in range(K)]
    if ring:                                                 # from the rim of the lining down to the disc: short, so it stays in its own pleat; closes the pocket for a look along the robe (when he lies on the ground)
        e = [(int(a_), int(b_)) for f in F[drop] for a_, b_ in zip(f, np.roll(f, -1)) if apex not in (a_, b_)]; ids = sorted({x for q in e for x in q}); lut = {x: K + 1 + i for i, x in enumerate(ids)}; near = {x: int(np.round(np.arctan2(V[x, 1] - c[1], V[x, 0] - c[0]) / (2 * np.pi / K))) % K for x in ids}; e_ = V[ids] - c; e_[:, 2] = 0; v = np.r_[v, V[ids] - e_ / np.linalg.norm(e_, axis=1)[:, None] * .006 - [0, 0, .014]]; w = np.r_[w, W[ids]]      # 6 mm further in and 14 mm lower than the rim: right behind the cloth it won single pixels in the game (black lines in Death)
        for a_, b_ in e:
            i, j = near[a_], near[b_]; s = (j - i + K // 2) % K - K // 2; tri.append((lut[a_], lut[b_], i)); m = i
            for _ in range(abs(s)): q = (m + np.sign(s)) % K; tri.append((lut[b_], q, m)); m = q
    tri = [x for k, x in enumerate(tri) if k not in lost]
    return drop, v, w / w.sum(1)[:, None], np.array(tri)
