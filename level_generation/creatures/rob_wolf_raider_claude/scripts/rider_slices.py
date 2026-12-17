"""Exploration: plane sections of a rider piece, printed as closed loops (centroid, radius, closed).
Usage: python3 rider_slices.py <pieces e.g. 4 or 4,0> <axis x|y|z or nx,ny,nz> <from> <to> <step> [ox,oy,oz]"""
import sys

import numpy as np

import rider_geom as G

D = G.load_dump()
co, tris, piece, group = D['co'], D['tris'], D['piece'], D['group']
pcs = [int(x) for x in sys.argv[1].split(',')]
keepv = np.isin(piece, pcs) & (group == 3)
tsel = keepv[tris].all(1)
T = tris[tsel]
ax = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(sys.argv[2])
ax = np.array(ax if ax else [float(v) for v in sys.argv[2].split(',')], float)
ax /= np.linalg.norm(ax)
o = np.array([float(v) for v in sys.argv[6].split(',')]) if len(sys.argv) > 6 else np.zeros(3)
for s in np.arange(float(sys.argv[3]), float(sys.argv[4]) + 1e-9, float(sys.argv[5])):
    loops = G.section(co, T, o + ax * s, ax)
    desc = '  '.join(f"[{l['centroid'][0]:+.3f},{l['centroid'][1]:+.3f},{l['centroid'][2]:+.3f} r{l['radius']:.3f}"
                     f"{'' if l['closed'] else ' open'}]" for l in sorted(loops, key=lambda l: l['centroid'][0]))
    print(f'{s:+.3f}: {desc}')
