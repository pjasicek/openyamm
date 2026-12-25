"""Where the mesh stretches: where.py <clip> [part ...]: the worst edges (rest place, joints, ratio, frame)."""
import sys
from motion import *
c = np.load(P / 'work/clips.npz'); k = sys.argv[1]; X = skin(c[k + '|R'], c[k + '|p']); E = np.unique(np.sort(np.vstack([FC[:, [0, 1]], FC[:, [1, 2]], FC[:, [2, 0]]]), 1), axis=0); L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L > .004]; L = L[L > .004]; EP = np.array(PARTS)[part[E[:, 0]]]; d = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L; m = d.max(0); f = d.argmax(0); w = lambda v: ' '.join(f'{NM[j][2:]}:{W[v, j]:.2f}' for j in np.argsort(-W[v])[:4] if W[v, j] > .02)
for n in sys.argv[2:] or np.unique(EP[m > 2]):
    i = np.flatnonzero(EP == n); print(n, 'edges over 2.0:', int((m[i] > 2).sum()), 'over 2.5:', int((m[i] > 2.5).sum()))
    for e in i[np.argsort(-m[i])[:5]]: a, b = E[e]; print(f'   {m[e]:.2f} f{f[e]} len {L[e] * 1000:.0f} mm {V[a].round(3)} [{w(a)}] - {V[b].round(3)} [{w(b)}]')
