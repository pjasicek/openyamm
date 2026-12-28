"""Single head pictures at a look, from the exported GLB: headspot.py <out.png> <size m> <res> <yaw,pitch,az,el[,dx,dy,dz in m from the head joint]> ... [clip=Standing t=0]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import read
from rast import portrait, sheet
A = [x for x in sys.argv[1:] if '=' not in x]; kw = dict(x.split('=') for x in sys.argv[1:] if '=' in x); ts, w = read.g.world(kw.get('clip', 'Standing')); i = abs(ts - float(kw.get('t', 0))).argmin(); f = read.F; col = read.color[f].mean(1); h = w['B_Head'][i][:3, 3]; cells = []
for q in A[3:]:
    q = [float(x) for x in q.split(',')]; v = read.sample(w, i, tuple(q[:2]))[:, :3] / 1000; v = v[:, [0, 2, 1]] * [1, -1, 1]; d = (q[4:] + [0, 0, 0])[:3]
    cells.append(portrait(v, f, col, q[2], q[3], np.array([h[0] + d[0], -h[2] + d[1], h[1] + d[2]]), float(A[1]), int(A[2]), ss=2, persp=1.0))
sheet(cells, 3, A[0])
