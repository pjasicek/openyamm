"""seat_blend.py: the folds painted on the trouser legs ended at the line where the legs go into the seat, which read as a separate wedge. Round that line both sides fade into one common tone (3D neighbourhood of both parts),
the fine grain stays. Reads work/tex/seat_src, writes maps/m302_body_base|normal.png. After thumb_paint.py, before far_bake.py."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
P = Path(__file__).resolve().parents[3]; WD = P / 'work/tex'; Q = WD / 'seat_src'; M = WD / 'maps'; R = np.load(WD / 'frozen/rig.npz', allow_pickle=True); nm = np.array([str(x) for x in R['parts']]); g = np.load(WD / 'frozen/geo_Body.npz'); pn = nm[g['part']]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
B = np.asarray(Image.open(Q / 'm302_body_base.png').convert('RGB')).astype(float); Nm = np.asarray(Image.open(Q / 'm302_body_normal.png').convert('RGB')).astype(float); N = len(B); assert N == 2048, N
def texels(sel):
    ys, xs, X, Nn = [], [], [], []
    for i in np.flatnonzero(sel):
        t = g['uv'][i] * [N, -N] + [0, N]; p = g['v'][g['f'][i]]
        if p[:, 2].min() > .64 or p[:, 2].max() < .42: continue
        lo, hi = np.floor(t.min(0) - 1).astype(int), np.ceil(t.max(0) + 1).astype(int); y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1]); b = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; c = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (b >= 0) & (c >= 0) & (b + c <= 1); W = np.stack([1 - b[m] - c[m], b[m], c[m]], 1); r, k = np.nonzero(m); ys.append(r + lo[1]); xs.append(k + lo[0]); X.append(W @ p); Nn.append(W @ g['n'][i])
    return np.concatenate(ys), np.concatenate(xs), np.vstack(X) * 1000, np.vstack(Nn)
S = {p: texels(pn == p) for p in ('Seat', 'Leg.L', 'Leg.R')}; tr = {p: cKDTree(s[2]) for p, s in S.items()}; out = {}
def inside(p, q):                                               # how far the texels of p lie outside (+) the surface of q
    d, j = tr[q].query(S[p][2]); n = S[q][3][j]; n = n / np.linalg.norm(n, axis=1)[:, None]; return ((S[p][2] - S[q][2][j]) * n).sum(1), d
line = []; free = {}
for p, others in (('Seat', ('Leg.L', 'Leg.R')), ('Leg.L', ('Seat', 'Leg.R')), ('Leg.R', ('Seat', 'Leg.L'))):
    f = np.ones(len(S[p][0]), bool)
    for q in others: s, d = inside(p, q); f &= (s > -1) | (d > 60); line.append(S[p][2][(abs(s) < 1.2) & (d < 4)])
    free[p] = f
line = np.vstack(line); L = cKDTree(line); print('line points', len(line), {p: int(f.sum()) for p, f in free.items()}); allX = np.vstack([S[p][2][free[p]] for p in S]); allC = np.vstack([B[S[p][0], S[p][1]][free[p]] for p in S]); rng = np.random.default_rng(1)
def low(X, C, Y, s):
    k = rng.permutation(len(X))[:60000]; d, j = cKDTree(X[k]).query(Y, 160, distance_upper_bound=2.5 * s, workers=2); C = np.vstack([C[k], [0, 0, 0]]); w = np.where(np.isfinite(d), np.exp(-.5 * (d / s) ** 2), 0) + 1e-9 * np.isfinite(d); return (C[np.minimum(j, len(k))] * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-9)[:, None], w.sum(1) > 1e-6
K = N // len(Nm); Wn = np.zeros((N, N)); o, hit = B.copy(), np.zeros((N, N), bool)      # the normal map is half as large
for p in S:
    y, x, X, _ = S[p]; d, _ = L.query(X); w = 1 - ss(6, 58, d); w = np.where(free[p], w, 1.); k = np.flatnonzero(w > .003); T, a = low(allX, allC, X[k], 24.); O, b = low(X[free[p]], B[y, x][free[p]], X[k], 8.); ok = a & b; k, T, O = k[ok], T[ok], O[ok]; o[y[k], x[k]] = B[y[k], x[k]] + w[k, None] * (T - O); Wn[y[k], x[k]] = .8 * w[k]; hit[y[k], x[k]] = True; print(p, len(k), 'texels', 'mean change', abs(o - B)[y[k], x[k]].mean().round(1))
used = np.zeros((N, N), bool)
for i in range(len(g['uv'])): t = (g['uv'][i] * [N, -N] + [0, N]); c = np.clip(np.rint(np.random.default_rng(0).dirichlet((1, 1, 1), 40) @ t - .5).astype(int), 0, N - 1); used[c[:, 1], c[:, 0]] = True
d, ii = distance_transform_edt(~hit, return_indices=True); m = (d > 0) & (d < 5) & ~used; o[m] = o[ii[0][m], ii[1][m]]; Wn[m] = Wn[ii[0][m], ii[1][m]]; wn = Wn.reshape(N // K, K, N // K, K).mean((1, 3))[..., None]; on = Nm * (1 - wn) + np.array([128, 128, 255]) * wn                                       # gutter
Image.fromarray(np.clip(o + .5, 0, 255).astype('u1')).save(M / 'm302_body_base.png'); Image.fromarray(np.clip(on + .5, 0, 255).astype('u1')).save(M / 'm302_body_normal.png')
