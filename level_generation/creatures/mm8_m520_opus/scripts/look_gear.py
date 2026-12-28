import sys
from geo import *
import eyeball
k = sys.argv[1]; w = sys.argv[2]; m = Mesh.load(P / 'work/skin.npz') if k == 'hi' else (Mesh.load(P / 'work/low.npz') if (P / 'work/low.npz').exists() and k == 'low' else Mesh.load(P / 'work/skin.npz'))
if k != 'low':
    for n, x in Mesh.load(P / f'work/gear_{k}.npz').p.items(): m.add(n, *x)
v, f, c = m.tris(); kind = np.concatenate([np.full(len(tri(q[1])), n) for n, q in m.p.items()])
def pt(p, i, c): c = np.array(c, float); e = kind[i] == 'Eye'; c[e] = eyeball.paint(p[e]); return c
for w in w.split(','):
    V = {'head': ([(0, 0), (35, 5), (90, 0), (180, 5), (-60, 0), (20, 40)], (0, -.06, 1.58), .52, 3), 'body': ([(0, 0), (35, 0), (90, 0), (180, 0)], (0, -.02, .92), 1.9, 4), 'hips': ([(0, 0), (60, 0), (180, 0), (0, -50)], (0, -.02, .88), .72, 4), 'arm': ([(0, 0), (90, 0), (-90, 0), (180, 0)], (.46, -.03, .98), .5, 4), 'boot': ([(0, 10), (90, 10), (-60, 15), (180, 10), (0, 60), (0, -80)], (.235, -.06, .20), .5, 3), 'neck': ([(0, 0), (30, 25), (-90, 0)], (0, -.12, 1.42), .45, 3)}[w]
    sheet([view(v, f, c, az=a, el=e, at=V[1], size=V[2], res=1100 if w == 'body' else 850, paint=pt) for a, e in V[0]], V[3], P / f'work/film/gear_{k}_{w}.png')
