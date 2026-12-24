"""Clay pictures of any work/*.npz mesh: look_body.py <npz> <out.png> [part ...]"""
import sys
from limb import *
from rast import *
print([n for n in dir() if n in ('Mesh', 'view', 'sheet')])
import os; CZ, SZ = float(os.environ.get("CZ", .86)), float(os.environ.get("SZ", 1.8)); L = Mesh.load(P / sys.argv[1]); print({k: (len(v[0]), len(v[1])) for k, v in L.p.items()}); use = sys.argv[3:] or list(L.p)
V, F, C = [], [], []; o = 0
for n in use: v, f, c = L.p[n]; f = tri(np.asarray(f) if len({len(x) for x in f}) == 1 else f); V.append(v); F.append(f + o); C.append(np.repeat(np.array(c, float)[None], len(f), 0) if np.ndim(c) == 1 else np.full((len(f), 3), .6)); o += len(v)
V, F, C = map(np.concatenate, (V, F, C)); print('box', V.min(0).round(3), V.max(0).round(3))
sheet([view(V, F, C, a, at=(0, 0, CZ), size=SZ, res=1000, wh=.62) for a in ('front', 'left', 'back', 'tq')], 4, P / sys.argv[2])
