"""Texel plan: surface of every game part (cm2), and the density each gets for given shares: density.py [body atlas px] [head atlas px] [fill]"""
import sys
from geo import *
import garments as G
A, H, fill = (int(sys.argv[1]) if len(sys.argv) > 1 else 2048), (int(sys.argv[2]) if len(sys.argv) > 2 else 1024), float(sys.argv[3]) if len(sys.argv) > 3 else .70
L = Mesh.load(P / 'work/low.npz'); ar = {}
for n, (v, f, c) in L.p.items():
    q = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2e-4; k = n.split('.')[0] if n != 'Jacket.lining' else n
    if k == 'Trousers': c_ = v[f].mean(1); s = (np.abs(np.degrees(np.arctan2(np.abs(c_[:, 0]) - .09, -(c_[:, 1] + .0))) - 90) < 24) & (c_[:, 2] > .49); ar['Trouser stripe'] = q[s].sum(); q = q[~s]
    ar[k] = ar.get(k, 0) + q.sum()
HEAD = {'Head', 'Eye', 'Hair', 'Locks'}; W = {'Jacket': 1.6, 'Collar': 1.3, 'Trouser stripe': 1.6, 'Sash': 1.1, 'Hand': 1.25, 'Studs': 1.2, 'Boot': 1.0, 'Trousers': .85, 'Sleeve': .9, 'Top': .75, 'Jacket.lining': .4, 'Sole': .5, 'Heel': .6}
for nm, px, keys in (('body', A, [k for k in ar if k not in HEAD]), ('head', H, [k for k in ar if k in HEAD])):
    w = {k: W.get(k, {'Eye': 1.6, 'Head': 1.2, 'Hair': .75, 'Locks': .75}.get(k, 1.)) for k in keys}; s = math.sqrt(px * px * fill / sum(ar[k] * w[k] ** 2 for k in keys)); print(nm, px, 'unit', round(s, 1), 'px/cm'); [print(f'   {k:16s}{ar[k]:8.0f} cm2 {s * w[k]:6.1f} px/cm  {100 * ar[k] * (s * w[k]) ** 2 / (px * px * fill):5.1f} %') for k in sorted(keys, key=lambda k: -ar[k] * w[k] ** 2)]
