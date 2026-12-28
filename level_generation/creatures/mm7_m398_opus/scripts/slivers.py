"""slivers.py: triangles of the game mesh whose height is under 1.5 mm at an edge of over 40 mm (they shade as hair lines), and neighbours folded over by more than 100 degrees, per part."""
from motion import *
t = V[FC]; e = np.linalg.norm(t - np.roll(t, -1, 1), axis=2); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); h = np.linalg.norm(n, axis=1) / e.max(1); pf = part[FC[:, 0]]; nn = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12); E = {}
for i, f in enumerate(FC):
    for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): E.setdefault((min(a, b), max(a, b)), []).append(i)
fold = np.zeros(len(FC), bool)
for q in E.values():
    if len(q) == 2 and nn[q[0]] @ nn[q[1]] < -.17: fold[q] = True
s = (h < .0015) & (e.max(1) > .040)
for i in np.unique(pf): print(f'{PARTS[i]:20s} tris {(pf == i).sum():5d} slivers {(s & (pf == i)).sum():3d} folded {(fold & (pf == i)).sum():3d}') if (s | fold)[pf == i].any() else None
