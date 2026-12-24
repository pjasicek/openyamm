"""The whole figure in the bind pose with all parts, detailed (row 1) and game resolution of the parts (row 2). python preview.py -> work/clay/figure.png, figure_mid.png"""
import numpy as np
import fast, gear, headgear
from shapes import *
def scene(K, hi):
    G = {**headgear.all_(K, hi), **gear.all_(K, hi), **({'eyes': headgear.eyeballs(K)} if hi else {})}; COL = {**headgear.COL, **gear.COL}; V, F, c, N, n = [K.V], [K.f], [np.tile(COL['skin'], (len(K.f), 1))], [normals(K.V, K.F1)], len(K.V)
    for k, (v, f) in G.items(): leafy = k == 'twigs' and not hi; f = tri(f); f = np.vstack([f, f[:, ::-1]]) if leafy else f; V.append(v); F.append(f + n); c.append(np.tile(COL[k], (len(f), 1))); n += len(v); N.append(headgear.bush_normals(K, v) if leafy else normals(v, f))
    return np.vstack(V), np.vstack(F), np.vstack(c), np.vstack(N), {k: len(tri(f)) for k, (v, f) in G.items()}
if __name__ == '__main__':
    K = Skin(); R = [scene(K, h) for h in (True, False)]; print('detailed', R[0][4]); print('game', R[1][4], 'sum', sum(R[1][4].values())); d = lambda s, az, at, sz, res, el=0: fast.draw(s[0], s[1], s[2], az, el, at, sz, res, 2, N=s[3])
    fast.save([[d(s, az, (0, 0, .91), 1.9, 900)[:, 130:770] for az in (0, -45, 90, 180)] for s in R], P / 'work/clay/figure.png'); fast.save([[d(s, az, (0, 0, 1.0), .78, 760) for az in (0, -60, 180, 60)] for s in R], P / 'work/clay/figure_mid.png')
    for h in (True, False):                                # how far each part dips under the skin (its hidden rims and lower ends do so on purpose)
        G = {**headgear.all_(K, h), **gear.all_(K, h)}
        for k, (v, f) in G.items(): f = tri(f); q = np.vstack([v[f].mean(1), v[f][:, [0, 1]].mean(1), v[f][:, [1, 2]].mean(1)]); dd, hit = fast.nearest(q, K.V, K.f, .03); b = (dd < -.0004) & (hit >= 0); print('detailed' if h else 'game', k, 'samples under the skin %.1f %%' % (100 * b.mean()), 'deepest mm %.1f' % (-1000 * dd[hit >= 0].min() if (hit >= 0).any() else 0))
    for h in (True, False): print('spear', sum(len(tri(f)) for v, f in gear.spear(h)))
