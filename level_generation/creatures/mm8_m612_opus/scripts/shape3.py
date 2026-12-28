"""shape3.py: the wicked face (28 Dec, "the user's word on the gog"): smooth moves of vertices of the head on the mesh of ready 1 (work/paint_base), figures in shape3.json. Brows down to the nose with a fold between them, hollow cheeks, the upper lip drawn up over the canines, jaw a little open, long uneven fangs. UVs, triangles, weights and joints stay.
Writes work/rig.npz, work/frozen/rig.npz and work/frozen/geo_*.npz. The paint (raster, stage) is made on the OLD face, so everything painted moves along."""
import json, shutil
from rt import *
from kit import between
K = 'work/paint_base'; S = json.loads((P / 'scripts/shape3.json').read_text()); r = Rig(f'{K}/rig.npz'); V0, W, F = r.V.copy(), r.W, r.F; V = V0.copy(); part = np.array(r.PN)[r.part]; skin = part == 'Skin'; jw = W[:, r.ix['B_Jaw']]; J = r.Bp[r.ix['B_Jaw']]; sx = np.sign(V0[:, 0])
w = lambda X: np.c_[np.abs(X[:, 0]), X[:, 1], X[:, 2]]; ball = lambda X, c, s: np.exp(-(((w(X) - c) / s) ** 2).sum(1)); front = ss(-.085, -.115, V0[:, 1]) * ss(1.42, 1.44, V0[:, 2])
# brows: the inner ends go down and forward, the outer ends stay; a fold between them
b = S['brow']; ax, y, z = w(V0).T; ridge = np.interp(ax, [0, .012, .03, .05, .066, .08], [1.586, 1.584, 1.588, 1.596, 1.601, 1.60]); m = np.where(z < ridge, ss(ridge - .0165, ridge - .004, z), ss(ridge + .030, ridge + .006, z)) * skin * front * ss(.085, .066, ax); dn = np.interp(ax, [0, .010, .022, .045, .07], [b['inner'] * .75, b['inner'], b['inner'] * .85, b['inner'] * .35 + b['outer'] * .65, b['outer']]); V[:, 2] -= dn * m; V[:, 1] -= b['out'] * m * np.interp(ax, [0, .006, .018, .05, .08], [-.4, .3, 1.1, .8, 0]); V[:, 1] += b['fold'] * skin * np.exp(-(ax / .0045) ** 2 - ((z - 1.588) / .014) ** 2) * front
# cheeks
c = S['cheek']; q = ball(V0, [.060, -.112, 1.500], [.019, .032, .020]) * skin; V[:, 0] -= sx * c['in'] * q; V[:, 1] += c['in'] * .5 * q; q = ball(V0, [.064, -.112, 1.540], [.015, .025, .011]) * skin; V[:, 0] += sx * c['bone'] * q; V[:, 1] -= c['bone'] * .7 * q
# lips: drawn up over the canines, a wrinkle beside the nose; the lower lip hangs a little
l = S['lip']; up = np.interp(ax, [0, .014, .034, .047, .058], [l['up'] * .75, l['up'] * .85, l['up'] + l['canine'], l['up'] * .8, 0]); inside = part == 'GumU'; m = ss(1.4635, 1.470, z) * ss(1.500, 1.476, z) * front * (1 - ss(.2, .7, jw)); V[:, 2] += up * m * skin; V[:, 1] -= .0015 * m * skin * ss(.055, .04, ax); V[inside, 2] += (up * ss(1.4705, 1.476, z) * .9)[inside]; q = ball(V0, [.027, -.150, 1.497], [.010, .03, .012]) * skin; V[:, 1] -= l['nose'] * 1.5 * q
m = ss(1.438, 1.450, z) * front * ss(.2, .7, jw) * skin * ss(.056, .040, ax); V[:, 2] -= l['low'] * m; V[:, 1] -= .001 * m
# fangs: longer from the root on, thicker, the canines lean outwards over the lip
for n, tab in S['teeth'].items():
    k = np.flatnonzero(part == n); i = np.abs(V0[k, 0][:, None] - [t[0] for t in tab]).argmin(1); s = -1 if n == 'TeethU' else 1
    for t in range(len(tab)): v = k[i == t]; x = V0[v]; root = x[:, 2].max() if s < 0 else x[:, 2].min(); h = (x[:, 2] - root) * s; H = h.max(); e = h / H; ce = x[h < .4 * H][:, :2].mean(0); _, le, th = tab[t]; V[v, 2] = root + s * h * le; V[v, :2] = ce + (x[:, :2] - ce) * th; V[v, 1] -= .0035 * e ** 1.6 * (th > 1.4) + .0012 * e; V[v, 0] += np.sign(tab[t][0]) * .0022 * e ** 1.6 * (th > 1.4); V[v, 2] += np.where(e < .1, .004 if s < 0 else -.007, .004 if s < 0 else 0); V[v, 0] -= np.sign(tab[t][0]) * S['teeth_in'] * ss(.020, .043, abs(tab[t][0])); V[v, 1] += S['teeth_in'] * .35 * ss(.036, .043, abs(tab[t][0]))
for n in ('GumU', 'GumL'): k = np.flatnonzero(part == n); g = ss(.018, .043, np.abs(V0[k, 0])); V[k, 0] -= np.sign(V0[k, 0]) * (S['teeth_in'] + .001) * g; V[k, 1] += S['teeth_in'] * .35 * g      # the ends of the gums stay inside the hollow cheeks
# jaw: a little open; tusks and beard go along with their root and do not turn towards the breast
a = math.radians(S['jaw_deg']); R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); turn = lambda X: (X - J) @ R.T + J; jx = skin | np.isin(part, ('TeethL', 'GumL')); V = np.where(jx[:, None], V + jw[:, None] * (turn(V) - V), V)
from scipy.spatial import cKDTree
tr = cKDTree(V0[skin]); dv = (V - V0)[skin]
for n in ('Tusk.L', 'Tusk.R', 'Goatee'): k = np.flatnonzero(part == n); x = V0[k]; o = x[:, 2] > x[:, 2].max() - .012; d = dv[tr.query(x[o].mean(0), 8)[1]].mean(0); g = np.interp(x[:, 2], [x[:, 2].min(), x[:, 2].max()], [.25, 1.]) if n == 'Goatee' else np.ones(len(k)); V[k] += np.c_[d[0] * g, d[1] * g, np.full(len(k), d[2])]; print(n, 'moved mm', (d * 1e3).round(1))
if __name__ == '__main__':
    g = dict(np.load(P / K / 'rig.npz')); g['v'] = V; np.savez_compressed(P / 'work/rig.npz', **g); shutil.copy2(P / 'work/rig.npz', P / 'work/frozen/rig.npz')
    def smn(X): n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); key = np.unique(np.c_[np.round(V0 * 2e4), r.part], axis=0, return_inverse=True)[1].ravel(); N = np.zeros((key.max() + 1, 3)); [np.add.at(N, key[F[:, i]], n) for i in range(3)]; return unit(N)[key]
    N0, N1 = smn(V0), smn(V)
    for x in ('Body', 'Head'): q = dict(np.load(P / K / f'geo_{x}.npz')); f = q['f']; q['n'] = unit(np.einsum('nkij,nkj->nki', between(N0[f], N1[f]), q['n'])); q['v'] = V; np.savez(P / f'work/frozen/geo_{x}.npz', **q)
    m = np.linalg.norm(V - V0, axis=1); print('moved', int((m > 1e-5).sum()), 'vertices, max mm', round(float(m.max() * 1000), 1), 'body untouched', bool((m[V0[:, 2] < 1.25] == 0).all()))
