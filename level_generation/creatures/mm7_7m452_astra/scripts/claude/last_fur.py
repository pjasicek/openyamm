"""last_fur.py: skin beside the armhole that lies over the fur (ray inwards meets fur within 3 cm, not so in the rest pose), per clip: most points at once, deepest; and stretch of the fur"""
from last_shape import *
from geo import Tree
from tex.tx import vn
b = Rig(W1 / 'rig.npz'); cl = clips(W1 / 'clips.npz'); C_ = b.f[np.isin(b.tag, ['FleeceL', 'FleeceR'])]; sf = b.f[b.tag == 'Skin']; sk = np.unique(sf); sk = sk[(b.v[sk][:, 2] > 1.1) & (b.v[sk][:, 2] < 1.45) & (np.abs(b.v[sk][:, 0]) > .1)]; e = np.vstack([C_[:, [0, 1]], C_[:, [1, 2]]]); L0 = np.linalg.norm(b.v[e[:, 0]] - b.v[e[:, 1]], axis=1)
def over(V): N = vn(V, sf)[sk]; d, i, _ = Tree(V, C_).ray(V[sk], -N, .03); return np.where(np.isfinite(d) & (d < .03) & (i >= 0), d, 0)
o0 = over(b.v) > 0
for c, (r, p) in cl.items():
    if c == 'Dead': continue
    q = []
    for k in range(0, len(r), 1 if c in ('Attack', 'Jog') else 4): V = b.skin(r[k], p[k]); d = over(V) * ~o0; st = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) / L0; q.append(((d > 0).sum(), d.max() * 1e3, np.percentile(st, 99), k))
    m = max(q); print(c, 'points', m[0], 'mm', round(max(x[1] for x in q), 1), 'frame', m[3], 'stretch p99', round(max(x[2] for x in q), 2))
