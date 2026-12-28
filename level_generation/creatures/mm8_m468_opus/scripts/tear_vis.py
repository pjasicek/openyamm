"""tear_vis.py [Clip:frame ..]: rays through the tear over the left thigh (192 directions, 4 mm grid; fringe does not count), backs of faces culled as in the game: how many enter the tear and leave the body without meeting a face. RIG=, CL= as in panel.py."""
import os, sys
from geo import *
import rt
r = rt.Rig(P / os.environ.get('RIG', 'work/frozen/rig.npz')); C = np.load(P / os.environ.get('CL', 'work/frozen/clips.npz')); F = r.g['f']; PN = [str(x) for x in r.g['parts']]; pt = r.g['part'][F[:, 0]]; TRS = np.isin(pt, [PN.index('Trousers'), PN.index('TrousersIn')])
key = np.unique(np.round(r.V * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); f = F[pt == PN.index('Trousers')]; e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; _, i, c = np.unique(np.sort(key[e], 1), axis=0, return_index=True, return_counts=True); b = e[i[c == 1]]; v = r.V[b].mean(1); b = b[(v[:, 0] > .19) & (v[:, 2] > .60) & (v[:, 2] < .77)]      # the rim of the tear
HH = (-60, -40, -20, 0, 15, 30, 50, 70); D_ = np.array([(np.cos(np.radians(h)) * np.array([np.sin(a), np.cos(a), 0]) + np.sin(np.radians(h)) * np.array([0, 0, 1.])) for h in HH for a in np.arange(24) * np.pi / 12]); g = np.arange(-.10, .1001, .004); u, w = (x.ravel() for x in np.meshgrid(g, g))
def holes(X):
    T = Tree(X, F); c0 = X[np.unique(b)].mean(0); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); out = np.zeros(len(D_), int)
    for q, d in enumerate(D_):
        a = un(np.cross(d, [0, 0, 1.])); k = np.cross(a, d); o = c0 + d * 3 + u[:, None] * a + w[:, None] * k; live = np.arange(len(o)); met = np.zeros(len(o), int); fur = pt == PN.index('Tufts'); pas = np.zeros(len(o), bool)      # a ray that meets only backs goes through
        for _ in range(12):
            t, i = T.ray(o[live], -d)[:2]; ok = i >= 0; end = live[~ok]; pas[end[met[end] > 0]] = 1; live, i, t = live[ok], i[ok], t[ok]
            if not len(live): break
            fr = fn[i] @ d > 0; met[live] += np.where((met[live] == 0) & fur[i], -99, 1); o[live] = o[live] - d * (t[:, None] + 1e-4); live = live[~fr]
        out[q] = pas.sum()
    return out
for s in sys.argv[1:] or ['Standing:0', 'Attack:21', 'Sprint:8', 'Death:20', 'Death:30', 'Death:45', 'Death:51', 'Death:57']:
    n, k = s.split(':'); X = r.skin(C[n + '|R'][int(k)][None], C[n + '|p'][int(k)][None])[0]; o = holes(X); q = int(o.argmax()); print(f'{s:12s} rays through {o.sum():5d}, worst view {o.max():3d} = {o.max() * .16:.0f} cm2 azimuth {(q % 24) * 15} height {HH[q // 24]}, 2nd..5th ' + ' '.join(f'{o[x]}@{(x % 24) * 15},{HH[x // 24]}' for x in np.argsort(-o)[1:5]) + f'', flush=True)
