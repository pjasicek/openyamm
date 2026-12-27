"""look.py out.png views cz size mesh[,mesh...] [part-prefix,...] : pictures of several work/*.npz together. env CX CY WH RES CULL SKIP"""
import sys, os
from limb import *
from rast import *
o, vw, cz, sz = sys.argv[1], sys.argv[2].split(','), float(sys.argv[3]), float(sys.argv[4]); m = Mesh(); E = os.environ.get
for x in sys.argv[5].split(','): m.p |= {k: (v[0], tri(v[1]), v[2]) for k, v in Mesh.load(P / f'work/{x}.npz').p.items()}
if len(sys.argv) > 6: pr = sys.argv[6].split(','); m.p = {k: q for k, q in m.p.items() if any(k.startswith(x) for x in pr)}
if E('SKIP'): m.p = {k: q for k, q in m.p.items() if not any(k.startswith(x) for x in E('SKIP').split(','))}
v, f, col = m.tris(); kinds = np.concatenate([np.full(len(q[1]), n) for n, q in m.p.items()]); print(len(f), {k: len(q[1]) for k, q in m.p.items()}); pt = tint(m, kinds=kinds, cloth=True) if E('TINT') else None
sheet([view(v, f, col, *((w,) if w in VIEW else map(float, w.split(':'))), at=(float(E('CX', 0)), float(E('CY', 0)), cz), size=sz, res=int(E('RES', 1000)), wh=float(E('WH', .62)), cull=bool(E('CULL')), paint=pt, persp=float(E('PERSP', 0))) for w in vw], int(E('COLS', len(vw))), P / o)
