"""T2R face graft: triangle statistics of work/face_graft.npz: facing (normal z / y bins), sizes, by height band."""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
f = np.load(HERE / 'work' / 'face_graft.npz')
V, T = f['V'], f['T']
A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
N = np.cross(B - A, C - A)
area = np.linalg.norm(N, axis=1) / 2
N /= np.maximum(2 * area[:, None], 1e-12)
cen = (A + B + C) / 3
print('tris', len(T), 'area cm2 total', round(area.sum() * 1e4, 1), 'median edge mm',
      round(float(np.median(np.linalg.norm(B - A, axis=1))) * 1000, 2))
for lo, hi in ((-1, -0.3), (-0.3, 0.3), (0.3, 0.7), (0.7, 1.01)):
    m = (N[:, 2] >= lo) & (N[:, 2] < hi)
    print(f'normal z in [{lo},{hi}): {int(m.sum())}')
print('normal y < -0.6 (under jaw):', int((N[:, 1] < -0.6).sum()))
for y0 in np.arange(1.42, 1.66, 0.02):
    m = (cen[:, 1] >= y0) & (cen[:, 1] < y0 + 0.02)
    print(f'y {y0:.2f}: {int(m.sum())}')
