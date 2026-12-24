"""Where the raised arm pushes the sleeve through the shoulder piece, the hidden cloth is tucked in further: reads rig.npz and clips.npz, writes work/tuck.npz, which low.py uses. Order: low.py notuck, rig_mesh.py, tuck.py new, low.py, rig_mesh.py"""
import sys
from geo import *
from rast import vnorm
import rt, cape as CP
r = rt.Rig('work/rig.npz'); d = np.load(P / 'work/clips.npz'); pn = np.array([str(x) for x in r.g['parts']])[r.g['part']]; fp = pn[r.g['f'][:, 0]]
ti = np.nonzero(pn == 'Tunic')[0]; ci = np.nonzero(pn == 'Capelet')[0]; k = CP.RW * CP.CW; out = r.g['f'][(fp == 'Capelet') & (r.g['f'].max(1) < ci[0] + k)]
e = np.sort(np.concatenate([out[:, [0, 1]], out[:, [1, 2]], out[:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True); rim = np.unique(u[n == 1]); f_ = P / 'work/tuck.npz'; old = np.load(f_) if f_.exists() and 'new' not in sys.argv else None
need = np.zeros(len(ti)); fr = {'Cast': range(8, 32, 2), 'Hit': range(3, 13, 2), 'Death': range(8, 24, 3), 'Walking': range(0, 28, 3), 'Jog': (0, 5, 10, 15), 'Fidget': range(10, 90, 12)}
from scipy.spatial import cKDTree
cf = r.g['f'][fp == 'Cape']; n0 = np.cross(r.V[cf[:, 1]] - r.V[cf[:, 0]], r.V[cf[:, 2]] - r.V[cf[:, 0]]); cf = cf[(n0[:, 1] > 0) & (r.V[cf].mean(1)[:, 2] > 1.0)]; back = np.clip((r.V[ti, 2] - 1.02) / .08, 0, 1) * np.clip((1.40 - r.V[ti, 2]) / .03, 0, 1) * (r.V[ti, 1] > .0) * (np.abs(r.V[ti, 0]) < .19); low = np.zeros(len(ti))
rest_far = cKDTree(r.V[rim]).query(r.V[ti])[0]
for c, fs in fr.items():
    fs = list(fs); X = r.skin(d[c + '|R'][fs], d[c + '|p'][fs]); worst = 0
    for x in X:
        g, i, q, _, m = Tree(x, out).near(x[ti], .04); so = ((x[ti] - q) * m).sum(1); a = np.where((i >= 0) & (g < .03) & (rest_far > .012) & (r.V[ti, 2] < 1.43), np.clip(so + .006, 0, .03), 0); need = np.maximum(need, a); worst = max(worst, (a - .006).max())
    for x in X:                                                  # the back of the tunic under the cape, just below the shoulder piece
        g, i, q, _, m = Tree(x, cf).near(x[ti], .04); so = ((x[ti] - q) * m).sum(1); low = np.maximum(low, np.where((i >= 0) & (g < .03), np.clip(so + .007, 0, .03), 0) * back)
    print(c, 'sleeve or tunic outside the shoulder piece by', round(1000 * worst, 1), 'mm')
need = need * np.clip((rest_far - .012) / .015, 0, 1); need = np.maximum(need, low); V0 = r.V[ti]
if old is not None and len(old['s']) == len(ti): need = need + old['s']
np.savez(f_, s=np.minimum(need, .022), n=len(ti)); print('TUCK', int((need > .001).sum()), 'verts, most', round(1000 * need.max(), 1))
