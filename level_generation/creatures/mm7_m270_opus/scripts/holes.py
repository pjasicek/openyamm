"""Holes as the game shows them (front faces only), the test of mm8_m412_opus/scripts/see_through.py on rig.npz and clips.npz without Blender:
a ray that meets a back face first and no front face within 25 mm behind it looks through the model. holes.py [clip ...] [step=.012] [frames=4] [deep=.025]: with deep=9 only places where the background shows count"""
import sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); a = sys.argv[1:]; kw = dict(x.split('=') for x in a if '=' in x); want = [x for x in a if '=' not in x]; ST = float(kw.get('step', .012)); NF = int(kw.get('frames', 4)); DEEP = float(kw.get('deep', .025)); V, F, W, part = g['v'], g['f'], g['w'], g['part']; PN = [str(x) for x in g['parts']]; BR, Bp = g['R'], g['pos']
def rays(X, D):
    """All hits of a grid of rays: (ray, depth, front?, face), sorted by ray and depth."""
    u = np.cross(D, [0, 0, 1.]); u /= np.linalg.norm(u); w = np.cross(u, D); q = np.c_[X @ u, X @ w] / ST; z = X @ D; lo = q.min(0); q = q - lo; nx = int(q[:, 0].max()) + 2; T = q[F]; a0 = np.ceil(T.min(1)).astype(int); a1 = np.floor(T.max(1)).astype(int); n = np.maximum(a1 - a0 + 1, 0); c = n[:, 0] * n[:, 1]; k = np.repeat(np.arange(len(F)), c)
    if not len(k): return (np.zeros(0, int),) * 4
    o = np.arange(len(k)) - np.repeat(np.cumsum(c) - c, c); x = a0[k, 0] + o % n[k, 0]; y = a0[k, 1] + o // n[k, 0]; A, B, C = T[k, 0], T[k, 1], T[k, 2]; e = lambda P_, Q: (Q[:, 0] - P_[:, 0]) * (y - P_[:, 1]) - (Q[:, 1] - P_[:, 1]) * (x - P_[:, 0]); w0, w1, w2 = e(B, C), e(C, A), e(A, B); s = w0 + w1 + w2; m = (np.abs(s) > 1e-9) & (((w0 >= 0) & (w1 >= 0) & (w2 >= 0)) | ((w0 <= 0) & (w1 <= 0) & (w2 <= 0))); k, s = k[m], s[m]; d = (w0[m] * z[F[k, 0]] + w1[m] * z[F[k, 1]] + w2[m] * z[F[k, 2]]) / s; r = (y * nx + x)[m]; i = np.lexsort((d, r)); return r[i], d[i], (s < 0)[i] if FLIP else (s > 0)[i], k[i]
g_ = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]
def dirs(az, el): z, e = math.radians(az), math.radians(el); return -np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)])
def test(X):
    out, n = [], 0
    for az, el in g_:
        r, d, fr, k = rays(X, dirs(az, el)); first = np.r_[True, r[1:] != r[:-1]]; n += first.sum(); i = np.nonzero(first & ~fr)[0]; ok = np.zeros(len(i), bool); j = i.copy(); live = np.ones(len(i), bool)
        for _ in range(8):                                 # the first front face behind decides
            j = j + 1; live &= (j < len(r)); jj = np.minimum(j, len(r) - 1); live &= r[jj] == r[i]; hit = live & fr[jj]; ok |= hit & (d[jj] - d[i] < DEEP); live &= ~hit
        out.append((k[i[~ok]], np.full((~ok).sum(), az * 100 + el)))
    return np.concatenate([x[0] for x in out]), np.concatenate([x[1] for x in out]), n
FLIP = False; X0 = V; r, d, fr, k = rays(X0, dirs(0, 15)); first = np.r_[True, r[1:] != r[:-1]]; FLIP = fr[first].mean() < .5     # which sign is a front face
if __name__ == '__main__':
    c = np.load(P / 'work/clips.npz') if (P / 'work/clips.npz').exists() and 'rest' not in want else None; T = {}; tot = 0; names = ['rest'] if c is None else [n for n in sorted({x[:-2] for x in c.files}) if not want or n in want]
    for nm in names:
        for f in ([0] if c is None else np.unique(np.linspace(0, len(c[nm + '|R']) - 1, NF).round().astype(int))):
            if c is None: X = V
            else: R, p = c[nm + '|R'][f], c[nm + '|p'][f]; A = R @ BR.transpose(0, 2, 1); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p - np.einsum('jab,jb->ja', A, Bp))
            k, az, n = test(X); tot += n
            for f_, z_ in zip(k, az): T.setdefault(PN[part[F[f_, 0]]], []).append((nm, z_, *V[F[f_]].mean(0)))
    print('HOLES', sum(map(len, T.values())), 'of', tot, 'rays that meet him')
    for n, q in sorted(T.items(), key=lambda x: -len(x[1])): p = np.array([x[2:] for x in q]); cl = {x[0]: sum(y[0] == x[0] for y in q) for x in q}; z = {int(x[1]): sum(y[1] == x[1] for y in q) for x in q}; print(f'  {n:18s}{len(q):5d} rest {np.median(p, 0).round(2)} spread {p.std(0).round(2)}', dict(sorted(cl.items(), key=lambda x: -x[1])[:3]), 'from', {f'{(k_ - (k_ % 100 if k_ % 100 < 50 else k_ % 100 - 100)) // 100}': v for k_, v in sorted(z.items(), key=lambda x: -x[1])[:3]})
