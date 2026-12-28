"""Stop C2, correction 2: the sleeve at the elbow without a fold that turns inside. On the inner side of a bent elbow the rows of the sleeve overtook one another and the game showed their dark backs.
Moves the points of rows 8 to 14 as little as possible so that along the arm every row stays in front of the one before it in every sampled frame of every clip. Writes work/elbow.npz (millimetres, both sleeves); assemble.py adds it."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); PIC = '--pic' in sys.argv; sys.argv = ['x']
import json, numpy as np; from scipy.optimize import least_squares; from scipy.sparse import lil_matrix; from motion import names, pos; P = Path(__file__).resolve().parents[1]
bones, parts = json.loads((P / 'work/mesh.json').read_text()); D = {p[0]: p for p in parts}['Doublet']; new = dict(np.load(P / 'work/tmp/new_M.npz')); bn = list(names); BP = np.array([pos[k] for k in names]); out = {}
FR = {'Attack': range(6, 40, 2), 'Hit': range(2, 24, 2), 'Death': range(4, 60, 5), 'Jog': range(0, 20, 3), 'Walk2': range(0, 32, 6), 'Standing': [0], 'Fidget': range(0, 88, 11)}
V0 = np.array(D[1]); n0 = len(V0) - 588; MOVED = dict(np.load(P / 'work/elbow.npz')) if (P / 'work/elbow.npz').exists() and json.loads((P / 'work/elbow_in_mesh.json').read_text() if (P / 'work/elbow_in_mesh.json').exists() else 'false') else {}
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for q, b in enumerate(('R_', 'L_')):
    I = n0 + 294 * q + np.arange(294); X = V0[I] - (MOVED[b] if b in MOVED else 0); W = np.zeros((294, len(bn)))
    for a, i in enumerate(I):
        for k, x in D[4][i].items(): W[a, bn.index(k)] = x
    js = np.flatnonzero(W.sum(0)); E = np.array(pos[b + 'Forearm']); lo, hi = 6, 15; A = []; T = []      # A: frame x point x 3 x 4
    for r, fr in FR.items():
        for f in fr:
            m = new[r][min(f, len(new[r]) - 1)]; R = m[js, :3, :3]; t = m[js, :3, 3] - np.einsum('jab,jb->ja', R, BP[js]); A.append((np.einsum('vj,jab->vab', W[:, js], R), W[:, js] @ t)); u = m[bn.index(b + 'Forearm'), :3, 3] - m[bn.index(b + 'UpperArm'), :3, 3]; d = m[bn.index(b + 'Hand'), :3, 3] - m[bn.index(b + 'Forearm'), :3, 3]; T.append((u / np.linalg.norm(u), d / np.linalg.norm(d)))
    H = np.array(pos[b + 'Hand']); ax = (H - E) / np.linalg.norm(H - E); s = ((X.reshape(21, 14, 3).mean(1) - E) @ ax); free = np.arange(lo * 14, hi * 14); N = len(free); up = np.array([a[0] for a in A]); tr = np.array([a[1] for a in A]); TT = np.array(T)
    def rows(dx):
        Y = X.copy(); Y[free] += dx.reshape(-1, 3); w = np.einsum('fvab,vb->fva', up, Y) + tr; G = w.reshape(len(w), 21, 14, 3); g = G[:, lo:hi + 1] - G[:, lo - 1:hi]; ph = ss(np.array([(s[r] + s[r - 1]) / 2 for r in range(lo, hi + 1)]), -55, 55)[None, :, None]; t = TT[:, 0][:, None] * (1 - ph) + TT[:, 1][:, None] * ph; t = t / np.linalg.norm(t, axis=2, keepdims=True); return np.einsum('frca,fra->frc', g, t), w
    want = np.minimum(np.array([s[r] - s[r - 1] for r in range(lo, hi + 1)])[None, :, None] * .22, 3.5)
    def res(dx):
        g, _ = rows(dx); d = dx.reshape(hi - lo, 14, 3); full = np.concatenate([np.zeros((1, 14, 3)), d, np.zeros((1, 14, 3))]); return np.r_[np.maximum(0, want - g).ravel() * 1.6, dx * .10, ((full[1:] - full[:-1]) * .10).ravel(), ((d - np.roll(d, 1, 1)) * .16).ravel()]
    g0 = rows(np.zeros(N * 3))[0]; nr = g0.size; F_ = len(A); sp = lil_matrix((len(res(np.zeros(N * 3))), N * 3), dtype=int)
    for fr_ in range(F_):
        for r in range(hi - lo + 1):
            for c in range(14):
                k = fr_ * (hi - lo + 1) * 14 + r * 14 + c
                for rr in (r - 1, r):
                    if 0 <= rr < hi - lo: sp[k, (rr * 14 + c) * 3:(rr * 14 + c) * 3 + 3] = 1
    k = nr; [sp.__setitem__((k + i, i), 1) for i in range(N * 3)]; k += N * 3
    for r in range(hi - lo + 1):
        for i in range(42):
            for rr in (r - 1, r):
                if 0 <= rr < hi - lo: sp[k + r * 42 + i, rr * 42 + i] = 1
    k += (hi - lo + 1) * 42
    for r in range(hi - lo):
        for i in range(42): sp[k + r * 42 + i, r * 42 + i] = 1; sp[k + r * 42 + i, r * 42 + (i - 3) % 42] = 1
    o = least_squares(res, np.zeros(N * 3), jac_sparsity=sp.tocsr(), method='trf', x_scale=1., max_nfev=60, tr_solver='lsmr'); g1 = rows(o.x)[0]; mv = np.zeros((294, 3)); mv[free] = o.x.reshape(-1, 3); out[b] = mv; print(b, 'rows overtaking, worst mm before', g0.min().round(1), 'after', g1.min().round(1), 'places', int((g0 < 0).sum()), '->', int((g1 < 0).sum()), 'moved at most', np.linalg.norm(mv, axis=1).max().round(1), 'mean of the moved', np.linalg.norm(mv[free], axis=1).mean().round(1))
np.savez(P / 'work/elbow.npz', **out)
