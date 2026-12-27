"""The worst edges with their weights: dbg_str.py <part> <clip> <frame> [n]"""
import sys
from anim import *
d = np.load(P / 'work/clips.npz'); b, c, f, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 8
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); E = E[BASE[E[:, 0]] == b]; L = np.linalg.norm(r.V[E[:, 0]] - r.V[E[:, 1]], axis=1); E, L = E[L > .006], L[L > .006]; X = r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0]; q = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L
w = lambda v: ' '.join(f'{NM[j][2:]}:{r.W[v, j]:.2f}' for j in np.argsort(-r.W[v])[:4] if r.W[v, j] > .01)
for i in np.argsort(-q)[:n]: print(round(float(q[i]), 2), 'len', round(1e3 * float(L[i])), *[f'| {r.V[v].round(3).tolist()} {w(v)}' for v in E[i]])
print('edges over 2.5:', int((q > 2.5).sum()), 'over 2:', int((q > 2).sum()))
