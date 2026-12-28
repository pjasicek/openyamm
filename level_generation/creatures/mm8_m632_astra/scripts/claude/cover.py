"""Clothing coverage: bare skin of trunk and legs (without head, arms, hands) in mm2 from 8 sides, summed, in every clip; and mail before the belt is beltmail.py's business. cover.py -> json line per clip, to be compared between two states"""
import sys, json
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
from rast import view
nm = N[F[:, 0]]; leg = np.isin(nm, ['LegL', 'LegR']) & (V[F].mean(1)[:, 2] > (430 if 'thigh' in sys.argv else 0)); r = {}
for c in lengths:
    for t in np.linspace(0, lengths[c], 7 if c != 'Standing' else 2)[:-1]:
        m = pose(c, t); v = skin_pose(m); x = np.c_[v[:, 0], -v[:, 1], v[:, 2]]; o = m[B][:3, 3]; z = 0; up = 0
        for az in range(0, 360, 45):
            p = view(x, F[:, ::-1], az=az, at=(o[0], -o[1], o[2] - 120), size=900, res=300, ss=1, buffers=True)[1]; h = p >= 0; q = np.zeros_like(h); q[h] = leg[p[h]]; z += q.sum() * 9
        r[f'{c} {t:.2f}'] = int(z)
print(json.dumps(r))
