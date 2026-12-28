"""Elbow of the last round, by hand: the flat side of the joint filled, the corners round it eased, the inner lip of the bracer drawn in until the skin closes it in every bend.
A solver for even face angles was tried twice and thrown away: it thinned the inside of the bend and opened a hole beside the bracer. elbow.py -> scripts/cr/elbow.json"""
import json
from refit import *
from scipy.spatial import cKDTree
g = load(); nm = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(nm)}; V, W = g['v'], g['w']; e, sh, ha = (g['pos'][ix['B_R_' + n]] for n in ('Forearm', 'UpperArm', 'Hand')); ua, fa = (e - sh) / np.linalg.norm(e - sh), (ha - e) / np.linalg.norm(ha - e); PT, MT = tags(g)
f = np.unique(g['f'][(MT == 'Guard')]); f = f[(V[f, 0] < 0)]; t = (V[f] - e) @ fa; lip = f[(t > .0345) & (t < .040)]
#   vertex: outwards mm, along the forearm mm, weights (None: as they were)
Q = {2119: (-2.5, 3.0, dict(Forearm=.48, Elbow=.52)), 2120: (4.0, 0, dict(Forearm=.36, Elbow=.64)), 2117: (3.0, 0, dict(Forearm=.42, Elbow=.58)), 2122: (-3.0, 5.0, dict(Forearm=.62, Elbow=.38)), 2116: (-2.5, 0, dict(UpperArm=.28, Elbow=.72)), 2121: (-3.5, 0, dict(UpperArm=.34, Elbow=.66)), 2125: (-2.0, 0, None), 2214: (-1.0, 0, dict(UpperArm=.70, Elbow=.30)), 2126: (2.5, 0, None), 2127: (2.5, 0, None), 2128: (2.0, 0, None), 2129: (3.0, 0, None)} | {int(i): (-7.5, 1.0, None) for i in lip}
T = cKDTree(V); out = []
for k, (o, a, w) in Q.items():
    x = V[k] - e; u = fa if x @ fa > 0 else ua; r = x - (x @ u) * u; r = r / np.linalg.norm(r); d = (r * o + fa * a) * .001; dist, m = T.query(V[k] * [-1, 1, 1]); assert dist < 2e-4, dist
    out.append(dict(idR=int(k), idL=int(m), d=d.round(6).tolist(), w=w or {nm[j][4:]: round(float(W[k, j]), 4) for j in np.flatnonzero(W[k])}))
(P / 'scripts/cr/elbow.json').write_text(json.dumps(out)); print('elbow', len(out), 'of them lip', len(lip))
