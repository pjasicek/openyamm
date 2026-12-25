"""where the shoulder plates lie deepest in the arm"""
from anim import *
import gates as G
d = G.d; V = r.V
for c, f, s in (('Standing', 14, 'R'), ('Cast', 16, 'R'), ('Hit', 11, 'R'), ('Attack', 0, 'R')):
    X = r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0]; PF = F[PT[F[:, 0]] == 'Pad.' + s]; Y0 = G.pts(V, PF); Y = G.pts(X, PF); e = G.dep(X, Y, G.ARMSF[s]) - G.dep(V, Y0, G.ARMSF[s]); o = np.argsort(-e)[:6]; dd, i, q, _, n = Tree(X, G.ARMSF[s]).near(Y[o], .06)
    for k, j in enumerate(o): v = G.ARMSF[s][i[k], 0]; print(c, f, 'mm', round(1e3 * e[j], 1), 'plate at rest', (1e3 * Y0[j]).round().astype(int).tolist(), 'skin at rest', PT[v], (1e3 * V[v]).round().astype(int).tolist(), 'push', n[k].round(2).tolist())
