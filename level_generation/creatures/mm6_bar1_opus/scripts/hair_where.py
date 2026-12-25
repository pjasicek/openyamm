"""where the hair goes deeper than at rest"""
from anim import *
import skel, gates as G
d = G.d; HI = G.vv('Hair', 'Locks'); BCF = G.fc('Body', 'Cuirass'); V = r.V; h0 = G.dep(V, V[HI], BCF, .03)
for n_, pa, q in skel.chains():
    if 'Hair' in n_: print(n_, (1e3 * np.asarray(q)).round().astype(int).tolist())
for c, f in (('Standing', 9), ('Attack', 21), ('Fidget', 52), ('Death', 4)):
    X = r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0]; e = G.dep(X, X[HI], BCF, .03) - h0; o = np.argsort(-e)[:8]
    for k in o[:8]: v = HI[k]; b = r.W[v].argsort()[::-1][:3]; dd, i, q, _, n = Tree(X, BCF).near(X[v:v + 1], .06); print(c, f, PT[v], 'mm', round(1e3 * e[k], 1), 'rest', (1e3 * V[v]).round().astype(int).tolist(), 'now', (1e3 * X[v]).round().astype(int).tolist(), 'against', PT[BCF[i[0], 0]], [(NM[j], round(float(r.W[v, j]), 2)) for j in b], 'at rest from it', round(1e3 * float(Tree(V, BCF).signed(V[v:v + 1], .2)[0]), 1))
