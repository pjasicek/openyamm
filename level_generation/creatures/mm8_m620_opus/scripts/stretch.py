"""Edge stretch of the skinned game mesh against rest (Astra tip 5): the longest-stretched visible edges near the shoulders in every clip. Over 2.5 the weave smears. stretch.py"""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, T = g['v'], g['w'], g['f']; N = [str(x) for x in g['names']]; PT = np.array([str(x) for x in g['parts']])[g['part'][T[:, 0]]]; ok = g['inner'][T].max(1) == 0
for part in ('Vest', 'Skin', 'Trousers'):
    F = T[ok & (PT == part)]; E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E, L = E[L > .008], L[L > .008]
    for k in sorted({x.split('|')[0] for x in c.files} - {'Dead'}):
        R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); best = []
        for f in range(0, len(R), 2): X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; r = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L; i = np.argsort(-r)[:1]; best.append((r[i[0]], f, i[0], int((r > 2.5).sum()), int((r > 1.8).sum())))
        b = max(best); print(f'{part:9s}{k:9s} worst {b[0]:.2f} at frame {b[1]}, rest place {V[E[b[2]]].mean(0).round(2).tolist()}, edges over 2.5: {max(x[3] for x in best)}, over 1.8: {max(x[4] for x in best)} of {len(E)}')
