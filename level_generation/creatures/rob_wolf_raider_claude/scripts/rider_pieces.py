"""Print every rider piece (group 3) and the horn (piece 2): vertex count, bounding box, centroid. No Blender."""
import numpy as np

import rider_geom as G

D = G.load_dump()
co, piece, group, tris = D['co'], D['piece'], D['group'], D['tris']
for pc in sorted(set(piece[(group == 3) | (piece == 2)].tolist())):
    m = (piece == pc) & ((group == 3) | (piece == 2))
    P = co[m]
    nt = int(m[tris].all(1).sum())
    print(f'PIECE {pc:3d} v{m.sum():5d} t{nt:5d} min {np.round(P.min(0), 3).tolist()} max {np.round(P.max(0), 3).tolist()}'
          f' c {np.round(P.mean(0), 3).tolist()}')
print('RIDER tris', int((group == 3)[tris].all(1).sum()), 'verts', int((group == 3).sum()))
