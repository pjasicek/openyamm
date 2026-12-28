"""parts, materials, triangles of work/final.npz"""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/final.npz'); V, F = g['v'], g['f']; T = V[F]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
for i, n in enumerate(map(str, g['parts'])):
    k = g['part'] == i
    if k.any(): print(n, k.sum(), f'{a[k].sum()*1e4:.0f}cm2', [str(g['mats'][m]) for m in np.unique(g['m'][k])], T[k].reshape(-1, 3).min(0).round(2), T[k].reshape(-1, 3).max(0).round(2), end=' ; ')
print(len(F), a.sum())
for f in ('s_skull', 'bow'): z = np.load(P / f'work/{f}.npz', allow_pickle=True); print(f, {k: z[k].shape for k in z.files})
