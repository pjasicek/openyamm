"""hs.py <out.png> <mesh> [skip prefixes] : head sheet: front, three-quarter, profile, back, from above, from below"""
import sys
from geo import *
from rast import portrait
m = Mesh.load(P / f'work/{sys.argv[2]}.npz'); m.p = {k: (q[0], tri(q[1]), q[2]) for k, q in m.p.items() if not (len(sys.argv) > 3 and any(k.startswith(x) for x in sys.argv[3].split(',')))}
v, f, c = m.tris(); z = 1.745; sheet([portrait(v, f, c, a, e, (0, -.14, z), .44, 800, persp=1.0) for a, e in ((0, 0), (38, 4), (90, 0), (150, 5), (20, 45), (15, -30))], 3, P / sys.argv[1])
