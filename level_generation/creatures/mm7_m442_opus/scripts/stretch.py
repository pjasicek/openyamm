"""Longest edges in motion against the rest pose: stretch.py [clip ...]. Lists for each part the worst edge of all frames (over 2.5 times and 15 mm longer = the weave smears)."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, F = g['v'], g['w'], g['f']; N = [str(x) for x in g['names']]; PT = [str(x) for x in g['parts']]; part = g['part']
E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); best = {}
for k in sys.argv[1:] or sorted({x.split('|')[0] for x in c.files} - {'Dead'}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); q = {}
    for f in range(0, len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; L = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); r = (L / np.maximum(L0, .004)) * (L - L0 > .015); bad = np.nonzero(r > 1.8)[0]
        for i in bad:
            n = PT[part[E[i, 0]]]; s = q.setdefault(n, [set(), 0, None]); s[0].add(i)
            if r[i] > s[1]: s[1] = r[i]; s[2] = (f, round(L0[i] * 1000, 1), round(L[i] * 1000, 1), V[E[i]].mean(0).round(3).tolist(), [N[j] + ' %.2f' % w for j, w in enumerate(W[E[i, 0]]) if w > .05], [N[j] + ' %.2f' % w for j, w in enumerate(W[E[i, 1]]) if w > .05])
    print('==', k, 'over 2.5:', {n: round(s[1], 1) for n, s in q.items() if s[1] > 2.5} or 'none')
    for n, s in sorted(q.items(), key=lambda x: -x[1][1])[:4]: print('  ', n, 'edges', len(s[0]), 'worst ratio', round(s[1], 2), 'frame, rest, posed mm, place, weights', *s[2])
