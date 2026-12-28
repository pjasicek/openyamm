import sys
from geo import *
import eyeball
m = Mesh.load(P / 'work/skin.npz'); v, f, c = m.tris(); e = np.concatenate([np.full(len(tri(q[1])), n == 'Eye') for n, q in m.p.items()])
def pt(p, i, c): c = np.array(c, float); k = e[i]; c[k] = eyeball.paint(p[k]); return c
if sys.argv[1] == 'head': sheet([view(v, f, c, az=a, el=l, at=(0, -.09, 1.61), size=.40, res=900, paint=pt, persp=1.6) for a, l in ((0, 0), (35, 5), (90, 0), (0, -20), (-60, 0), (20, 35))], 3, P / 'work/film/skin_head.png')
elif sys.argv[1] == 'torso': sheet([view(v, f, c, az=a, at=(0, -.02, 1.22), size=.80, res=1000, paint=pt) for a in (0, 35, 180, 140)], 4, P / 'work/film/skin_torso.png')
else: sheet([view(v, f, c, az=a, at=(0, -.02, .92), size=1.9, res=1300, paint=pt) for a in (0, 35, 90, 180)], 4, P / 'work/film/skin_body.png')
