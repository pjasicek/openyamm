"""Debug helper: the thigh seed search of rider_joints.leg."""
import numpy as np

import rider_geom as G
from rider_trace import trace

D = G.load_dump()
co, tris, piece, group = D['co'], D['tris'], D['piece'], D['group']
P0 = (group == 3) & (piece == 0)
T0 = tris[P0[tris].all(1)]
x0 = -0.0
for sg in (-1, 1):
    for y in np.arange(-0.12, 0.05, 0.02):
        L = [l for l in G.section(co, T0, np.array([0, y, 0]), np.array([0, 1.0, 0]))
             if l['closed'] and (l['centroid'][0] - x0) * sg > 0.2 and l['centroid'][2] > 1.75]
        print(sg, round(y, 3), [(np.round(l['centroid'], 3).tolist(), round(l['radius'], 3)) for l in L])
        if L:
            seed = max(L, key=lambda l: l['centroid'][2])['centroid']
            tr = trace(co, T0, seed, np.array([sg * 0.25, -1.0, -0.25]), step=0.02, nmax=40, rmax=0.27)
            print('  trace', len(tr), [np.round(t[0], 3).tolist() for t in tr[:3]])
            break
