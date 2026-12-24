"""Which parts lie along a line: pick.py mesh x,y,z dx,dy,dz"""
import sys
from geo import *
m = Mesh.load(P / 'work' / (sys.argv[1] + '.npz')); o = np.array([[float(x) for x in sys.argv[2].split(',')]]); d = un(np.array([float(x) for x in sys.argv[3].split(',')])); h = []
for n, (v, f, c) in m.p.items():
    f = tri(np.asarray(f)); T = Tree(v, f); q = o.copy(); s = 0
    for _ in range(12):
        r = T.ray(q, d); t = r[0][0]
        if not np.isfinite(t): break
        i = int(np.ravel(r[1])[0]) if len(r) > 1 else -1; fn = np.cross(v[f[i, 1]] - v[f[i, 0]], v[f[i, 2]] - v[f[i, 0]]) @ d if i >= 0 else 0; s += t; h.append((round(s, 4), n, 'front' if fn < 0 else 'BACK')); q = q + d * (t + 1e-5); s += 1e-5
print(*sorted(h), sep='\n')
