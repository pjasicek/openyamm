"""the detailed clothes, clay and preview colours: suitlook.py out.png [views] [z] [size]"""
import sys
from geo import *
import suit as G
m = Mesh.load(P / 'work/suit.npz'); H = Mesh.load(P / 'work/head.npz'); vs = [tuple(map(float, q.split(':'))) for q in (sys.argv[2] if len(sys.argv) > 2 else '0:0,-35:5,90:0').split(',')]; z, S = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (1.12, .85)
v = np.vstack([m.p['Tunic'][0], m.p['Tunic.black'][0]]); f = np.vstack([m.p['Tunic'][1], m.p['Tunic.black'][1] + len(m.p['Tunic'][0])]); _, i, inv = np.unique(np.round(v, 6), axis=0, return_index=True, return_inverse=True); v, f = v[i], inv.ravel()[f]
lv, lf, _ = m.p['Leggings']; A = np.vstack([v, lv]); F = np.vstack([f, tri(np.asarray(lf)) + len(v)]).astype('i4'); k = len(f)
def pt(p, i, c): c = np.array(c, float); g = i < k; c[g] = G.paint(p[g]); c[~g] = G.LEG; return c
cells = [view(A, F, (.62, .60, .58), a, e, (0, 0, z), S, 900, light=(.7, .6, .35)) for a, e in vs] + [view(A, F, (.62, .60, .58), a, e, (0, 0, z), S, 900, light=(.6, .7, .4), paint=pt) for a, e in vs]; sheet(cells, len(vs), P / sys.argv[1])
