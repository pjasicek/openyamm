"""Sliver triangles of the final game mesh: smallest angle per part, how many below 8 degrees and how many of those lie on a bright smooth face (both long edges inside the part, bend below 30 degrees)."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/final.npz'); V, F = g['v'].astype(float), g['f']; e = np.stack([np.linalg.norm(V[F[:, (i + 1) % 3]] - V[F[:, (i + 2) % 3]], axis=1) for i in range(3)], 1); a = np.degrees(np.arccos(np.clip(np.stack([(e[:, (i + 1) % 3] ** 2 + e[:, (i + 2) % 3] ** 2 - e[:, i] ** 2) / (2 * e[:, (i + 1) % 3] * e[:, (i + 2) % 3] + 1e-15) for i in range(3)], 1), -1, 1))).min(1)
n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15; k = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].reshape(-1)[F]; E = {}
for i, q in enumerate(k):
    for j in range(3): E.setdefault(tuple(sorted((q[j], q[(j + 1) % 3]))), []).append(i)
flat = np.zeros(len(F), bool)
for i in np.nonzero(a < 8)[0]: nb = [x for j in range(3) for x in E[tuple(sorted((k[i][j], k[i][(j + 1) % 3])))] if x != i]; flat[i] = sum(n[x] @ n[i] > .87 for x in nb) >= 2
for p, nm in enumerate(map(str, g['parts'])):
    m = (g['part'] == p) & (a < 8)
    if m.any(): print(f'{nm:20s} below 8 deg {m.sum():3d}, on a smooth face {(m & flat).sum():3d}, smallest {a[m].min():.1f}')
print('all', len(F), 'below 8 deg', (a < 8).sum(), 'on a smooth face', flat.sum())
