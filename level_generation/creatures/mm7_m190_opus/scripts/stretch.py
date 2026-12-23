"""How far visible edges are pulled: stretch.py [clip ...] (python3 with numpy). Rest length over 5 mm, inside one part; over 2.5 times the weave smears."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, F, W, B, BR = g['v'], g['f'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]; PN = np.array([str(x) for x in g['parts']])[g['part']]
E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); m = (L > .005) & (PN[E[:, 0]] == PN[E[:, 1]]); E, L = E[m], L[m]
for k in sys.argv[1:] or ('Attack', 'Running', 'Sprint', 'Hit', 'Death'):
    R, p = c[k + '|R'], c[k + '|p']; out = {}
    for f in range(len(R)):
        A = R[f] @ BR.transpose(0, 2, 1); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p[f] - np.einsum('jab,jb->ja', A, B)); r = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L
        for q in np.nonzero(r > 1.9)[0]:
            n = PN[E[q, 0]]; o = out.setdefault(n, [0, 0, 0, 0, set()]); o[4].add(q)
            if r[q] > o[0]: o[:4] = [r[q], f, q, L[q]]
    print(k, '; '.join(f"{n} x{o[0]:.1f} f{o[1]} {o[3] * 1000:.0f}->{o[0] * o[3] * 1000:.0f} mm at {((V[E[o[2], 0]] + V[E[o[2], 1]]) / 2).round(2).tolist()} edges {len(o[4])}" for n, o in sorted(out.items(), key=lambda z: -z[1][0]) if o[0] > 2) or 'nothing over 2')
    if '-v' in sys.argv or k == 'Attack':
        for n, o in sorted(out.items(), key=lambda z: -z[1][0])[:2]: print('   ', n, [[(NM[i], round(float(W[v, i]), 2)) for i in np.argsort(-W[v])[:4] if W[v, i] > 0] for v in E[o[2]]])
