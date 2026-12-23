"""turn.py out.png [low|high] [az:el,..] [z] [size] [res]: portrait-lit pictures of the whole mesh"""
import sys
from geo import *
import rast
a = sys.argv[1:] + [None] * 6; m = Mesh()
if a[1] == 'low': m = Mesh.load(P / 'work/low.npz')
else:
    for x in ('garments', 'skin', 'boots', 'hair', 'head'):
        for n, v in Mesh.load(P / 'work' / (x + '.npz')).p.items():
            if not (x == 'head' and n == 'Skin'): m.p[n] = v
v, f, c = m.tris(); pt = tint(m, cloth=a[1] == 'low'); z, s, r = float(a[3] or .83), float(a[4] or 1.72), int(a[5] or 1000); at = (float(sys.argv[7]) if len(sys.argv) > 7 else 0, -.03, z)
cl = [rast.portrait(v, f, c, *map(float, q.split(':')), at, s, r, persp=6, paint=pt) for q in (a[2] or '0:0,-35:4,90:0,180:0').split(',')]
if r == 1000 and s > 1: cl = [q[:, 200:800] for q in cl]
sheet(cl, len(cl), P / a[0])
