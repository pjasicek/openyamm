"""Head from one metre in every look the game can ask for, from the exported GLB: headturn.py <out.png> [clip] [t] [res] [size m]
Columns: look 0, the four corners, the two sides; rows: seen from the front, from the side he turns away from, from above, from below."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import read
from rast import portrait, sheet
A = sys.argv[1:]; clip = A[1] if len(A) > 1 else 'Standing'; t = float(A[2]) if len(A) > 2 else 0; res = int(A[3]) if len(A) > 3 else 420; size = float(A[4]) if len(A) > 4 else .52
ts, w = read.g.world(clip); i = abs(ts - t).argmin(); f = read.F; col = read.color[f].mean(1); cells = []
turns = [(0, 0), (-25, -15), (-25, 15), (25, -15), (25, 15), (25, 0), (0, 15)]; h = w['B_Head'][i][:3, 3]
for az, el in ((0, 0), (-60, 5), (60, 5), (150, 15), (0, 35), (0, -30)):
    for tr in turns: v = read.sample(w, i, tr)[:, :3] / 1000; v = v[:, [0, 2, 1]] * [1, -1, 1]; cells.append(portrait(v, f, col, az, el, np.array([h[0], -h[2] - .03, h[1] + .03]), size, res, ss=2, persp=1.1))
sheet(cells, len(turns), A[0])
