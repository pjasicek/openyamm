"""Tip 5: longest edges against rest over all frames, per part (blended parts only can stretch)."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, F, W = g['v'], g['f'], g['w']; N = [str(x) for x in g['parts']]; e = np.unique(np.sort(np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]], 1), axis=0); L = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); ok = L > .004; e, L = e[ok], L[ok]; ep = g['part'][e[:, 0]]; best = {}
for k in c.files:
    if not k.endswith('|R'): continue
    n = k[:-2]
    if n in ('Dead', 'Taunt', 'Look', 'Swipe'): continue
    R, p = c[k].astype(float), c[n + '|p'].astype(float); A = R @ g['R'].transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, g['pos'])
    for i in range(0, len(R), 2):
        X = np.einsum('vj,jab,vb->va', W, A[i], V, optimize=True) + W @ t[i]; q = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / L
        for j in np.unique(ep):
            m = ep == j; a = q[m].max()
            if a > best.get(N[j], (0,))[0]: best[N[j]] = (round(float(a), 2), n, i, round(float(L[m][q[m].argmax()] * 1000)))
for n, b in sorted(best.items(), key=lambda x: -x[1][0])[:12]: print(n, *b, 'mm at rest')
