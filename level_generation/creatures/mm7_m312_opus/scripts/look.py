"""look.py out.png view[,view] size z tag... : clay of the named work/*.npz together"""
from geo import *
import sys
out, vs, size, z, res = sys.argv[1], sys.argv[2].split(','), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); M = Mesh()
for q in sys.argv[6:]:
    for k, x in Mesh.load(P / f'work/{q}.npz').p.items():
        if k != 'Torso': M.p[q + k] = x
c = []
for a in vs: az, el = (a.split('/') + ['5'])[:2]; c.append(M.view(float(az), float(el), (0, -.03, z), size, res))
sheet(c, min(len(c), 4), out)
