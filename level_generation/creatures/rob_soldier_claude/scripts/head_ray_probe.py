"""Ray probe on the head primitive: triangles hit by a ray along -z/+z (or x) through a point, with their depth and
normal, to see the coif's layers. Usage: head_ray_probe.py x y [axis z|x]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import head_projection as HP  # noqa: E402

x, y = float(sys.argv[1]), float(sys.argv[2])
axis = sys.argv[3] if len(sys.argv) > 3 else 'z'
pos, tri, nrm = HP.head()
d = np.load(Path(__file__).resolve().parents[1] / 'work' / 'head_before.npz')
part = d['part']
a, b, c = pos[tri[:, 0]], pos[tri[:, 1]], pos[tri[:, 2]]
if axis == 'z':
    P2 = lambda p: p[:, [0, 1]]
    q = np.array([x, y])
else:
    P2 = lambda p: p[:, [2, 1]]
    q = np.array([x, y])
A, B, C = P2(a), P2(b), P2(c)
den = (B[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 1] - C[:, 1])
l0 = ((B[:, 1] - C[:, 1]) * (q[0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (q[1] - C[:, 1])) / den
l1 = ((C[:, 1] - A[:, 1]) * (q[0] - C[:, 0]) + (A[:, 0] - C[:, 0]) * (q[1] - C[:, 1])) / den
l2 = 1 - l0 - l1
hit = (l0 >= 0) & (l1 >= 0) & (l2 >= 0) & (np.abs(den) > 1e-12)
k = 2 if axis == 'z' else 0
for t in np.flatnonzero(hit):
    depth = l0[t] * a[t, k] + l1[t] * b[t, k] + l2[t] * c[t, k]
    n = l0[t] * nrm[tri[t, 0]] + l1[t] * nrm[tri[t, 1]] + l2[t] * nrm[tri[t, 2]]
    print(f'tri {t}: {axis} {depth:.4f} normal {np.round(n / np.linalg.norm(n), 2)}')
