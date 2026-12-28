"""floor_fit.py [write]: how far each gait's planted foot must be lifted per key (m, 'raise' in work/gaits.json, counted from the first contact) so that no toe or heel is more than MAX under the floor on keys and half keys. Smallest squares."""
import sys, json, numpy as np, gaits, export, between
from scipy.optimize import minimize
from rig import *
MAX, KEY = 2.8, .3; parts, names = body(); C = json.loads((P / 'work/gaits.json').read_text())
def low(k, c):
    q = gaits.gait(k, c)[0]; A, a = between.both(*export.full(k, q)); o = {}
    for S in ('Left', 'Right'):
        V = {}
        for (v, f, m, j, _), n in zip(parts, names):
            if n.startswith(('Toe.', 'Foot.', 'Meta.toe')) and n.endswith('.' + S[0]): V.setdefault(j, []).append(v)
        o[S] = np.min([((np.vstack(v) - JX[j]) @ np.swapaxes(A[:, j], 1, 2))[..., 2].min(1) + a[:, j, 2] for j, v in V.items()], 0) * 1000
    return o, q['f0']
for k in C:
    c = dict(C[k]); c.pop('raise', None); n = c['n']; tot = np.zeros(n)
    for it in range(4):
        o, f0 = low(k, dict(c, **{'raise': (tot / 1000).tolist()})); need = np.full(2 * n, 99.)
        for S in o:       # phase from the first contact, as gaits.py counts it
            z = o[S][:-1]; st = f0[S]; need = np.minimum(need, np.roll(z, -2 * st))
        if it == 0: print(k, 'before: lowest key', need[::2].min().round(1), 'half key', need[1::2].min().round(1), 'first contact at', st)
        d = np.where(np.arange(2 * n) % 2, -MAX, -KEY) - need; m = n; x0 = np.zeros(m)
        r = minimize(lambda x: ((x + tot) ** 2).sum() + .4 * (np.diff(np.r_[x + tot, 0]) ** 2).sum(), np.maximum(d[::2], 0), constraints=[dict(type='ineq', fun=lambda x: np.stack([x, (x + np.roll(x, -1)) / 2], 1).ravel() - d)], bounds=[(-t, None) for t in tot], method='SLSQP'); tot = tot + r.x
    tot = np.where(tot < .05, 0, tot); o, f0 = low(k, dict(c, **{'raise': (tot / 1000).tolist()})); lv = (tot[:np.flatnonzero(tot).max() + 1] / 1000).round(5).tolist() if tot.any() else []; C[k]['raise'] = lv; print('  raise mm', (np.array(lv) * 1000).round(1).tolist()); print('  after: keys', {S: round(float(z[::2].min()), 1) for S, z in o.items()}, 'half keys', {S: round(float(z[1::2].min()), 1) for S, z in o.items()}, flush=True)
if 'write' in sys.argv: (P / 'work/gaits.json').write_text(json.dumps(C))
