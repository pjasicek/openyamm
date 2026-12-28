"""Skirt under a raised knee, mm2 per frame, worst of three front views: 'skin' = thigh pixels whose next piece above AND below in the column is belt or skirt (thigh through the top of the apron);
'lining' = lining pixels with outer mail both above and below. legmail.py [clip:t,...]"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
import numpy as np
from pose import *
from rast import view
nm = N[F[:, 0]].astype(str); K = np.zeros(len(nm), int)
for k, q in ((1, ('LegL', 'LegR')), (2, ('Apron',)), (3, ('Scales',)), (4, ('Belt', 'Buckle'))): K[np.isin(nm, q)] = k
def runs(col):
    e = np.r_[0, np.flatnonzero(np.diff(col)) + 1, len(col)]; return [(int(col[p]), int(p), int(q)) for p, q in zip(e[:-1], e[1:])]
def poke(clip, t, M_=None):
    m = pose(clip, t); v = skin_pose(m) if M_ is None else M_(m); x = np.c_[v[:, 0], -v[:, 1], v[:, 2]]; f = F[:, ::-1]; o = m['B_Pelvis'][:3, 3]; w = [0, 0]
    for az in (-25, 0, 25):
        i = np.asarray(view(x, f, az=az, el=0, at=(o[0], -o[1], o[2] - 40), size=500, res=250, ss=1, buffers=True)[1]); k = np.where(i >= 0, K[i], 0); s = [0, 0]
        for c in k.T:
            r = runs(c)
            for p, q, n in zip(r, r[1:], r[2:]):
                if q[0] == 1 and p[0] in (2, 3, 4) and n[0] in (2, 3): s[0] += q[2] - q[1]
                if q[0] == 2 and p[0] == 3 and n[0] == 3: s[1] += q[2] - q[1]
        w = [max(w[0], s[0] * 4), max(w[1], s[1] * 4)]
    return w
FR = [(c, t) for c in lengths if c != 'Fidget' for t in np.arange(0, lengths[c], lengths[c] / (8 if c in strides else 5))]
if __name__ == '__main__':
    fr = [(q.split(':')[0], float(q.split(':')[1])) for q in sys.argv[1].split(',')] if len(sys.argv) > 1 else FR
    best = {}
    for c, t in fr: best.setdefault(c, []).append(poke(c, t))
    for c, q in best.items(): print(f'{c:9s} skin', ' '.join(str(r[0]) for r in q), '| lining', ' '.join(str(r[1]) for r in q), flush=True)
