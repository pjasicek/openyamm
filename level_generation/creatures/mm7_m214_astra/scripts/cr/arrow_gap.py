"""Room between the arrow in the hand (whole length, with head and feathers) and bow, string, head, hair, quiver, trunk and bow arm, mm, frames 12 to 21 and between them; the nearest part is named. arrow_gap.py"""
from view import *
from scipy.spatial import cKDTree
import geom as G
M = Model(face=False); c = np.load(P / 'work/cr/clips.npz'); ix = RIG.ix; R, p = c['Attack|R'], c['Attack|p']; al = M.p[M.f[:, 0]] == 'Arrow.live'; hand = M.p[M.f[:, 0]] == 'Hand.R'; oth = M.f[~al & ~hand & (M.m != 'String')]; T = lambda v, f, k: np.concatenate([(i * v[f[:, 0]] + j * v[f[:, 1]] + (k - i - j) * v[f[:, 2]]) / k for i in range(k + 1) for j in range(k + 1 - i)])
old = None
for f in np.arange(12, 22):
    v, _ = M.pose(R[f], p[f], 1.)
    for h in (0, .5):
        if h and f == 21: break
        if h: w, _ = M.pose(R[f + 1], p[f + 1], 1.); v2 = .5 * (v + w)
        else: v2 = v
        q = T(v2, M.f[al], 6); a, b, d = (v2[oth[:, i]] for i in range(3)); dist, k = cKDTree((a + b + d) / 3).query(q, 12); best = np.full(len(q), 9.); who = np.zeros(len(q), int)
        for i in range(12): Q, _ = G.closest(q, a[k[:, i]], b[k[:, i]], d[k[:, i]]); e = np.linalg.norm(Q - q, axis=1); m = e < best; best[m] = e[m]; who[m] = k[m, i]
        i = best.argmin(); print(f + h, 'nearest %.0f mm' % (1000 * best[i]), M.p[oth[who[i], 0]], M.m[~al & ~hand & (M.m != 'String')][who[i]])
