"""settle_dead.py: solves the offsets of the last pose of Death (dead.json, read by fit.py): head, both hands, club, seat and the back of the skirt come to lie 0 to 8 mm over the floor."""
import json
from posed import *
from scipy.optimize import minimize
d = dict(np.load(P / 'work/c/M440.npz', allow_pickle=True)); part = d['parts'].astype(str); T = 87 / 60; sel = lambda *n: np.array([any(q.startswith(a) for a in n) for q in part])
G = dict(head=sel('Helmet', 'Crest', 'Face', 'Cross', 'Band', 'Rim'), horn=sel('Horn'), handL=sel('PalmL', 'DigitL'), handR=sel('PalmR', 'DigitR'), arms=sel('ArmL', 'ArmR', 'Bicep', 'Wrap', 'Cuff', 'Plate'), belt=sel('Belt'), trunk=sel('Barrel', 'Hips', 'Vest'), legs=sel('Leg', 'Foot', 'Toe', 'Nails', 'Shin', 'Greave')); SK = sel('Skirt'); c = np.load(P / 'work/c/Club.npz')['v'] * 1000; k = J.index('Club')
z = np.load(P / 'work/g/cloth_start.npz'); q, R_ = z['Death|B|p'][-1] / 1000, z['Death|B|r'][-1]; sk = [i for i, n in enumerate(J) if n.startswith('Skirt_B')]
def heights(x):
    fit.DEAD.clear(); fit.DEAD.update(hip=x[0] / 100, arch=x[1], neck=x[2], head=x[3], right=list(x[4:9]) + [0], left=list(x[9:13])); p, r = fit.frames('Death', np.array([0, T]), T); p, r = p[1], r[1]; p[sk] = (q - REST[0] / 1000) @ r[0].T + p[0]; r[sk] = r[0] @ R_
    y = fit.skinned(d['vb'] / 1000, d['j'], d['w'], p, r)[:, 1] * 1000; cl = c @ r[k][1] + p[k][1] * 1000; return {**{n: y[m].min() for n, m in G.items()}, 'skirt': y[SK].min(), 'club': cl.min()}
W = dict(head=2, handL=3, handR=3, belt=9, trunk=0, legs=0, skirt=2, club=2)
def cost(x):
    h = heights(x); o = min(h.values()); return sum((h[n] - o - t) ** 2 * (.3 if n == 'belt' else 1) for n, t in W.items()) + .15 * (x ** 2).sum()
x = np.zeros(13); print({a: round(b) for a, b in heights(x).items()})
for it in range(3): o = minimize(cost, x, method='Powell', options=dict(maxiter=6, xtol=.02, ftol=1e-3)); x = o.x; h = heights(x); m = min(h.values()); print(round(o.fun, 1), {a: round(b - m, 1) for a, b in h.items()}, x.round(1).tolist())
(P / 'scripts/claude/dead.json').write_text(json.dumps(dict(fit.DEAD)))
