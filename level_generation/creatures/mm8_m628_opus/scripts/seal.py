"""Closes what one looked through at the legs, by position and weight only: the cuff's free inner ring sits on the breeches' free lower ring, straps and the torn hem's lining go with the cloth under them. Called by panelfix.py after the fit."""
import numpy as np
from collections import Counter
def free(F, V):                                            # positions (keys) on free edges and all vertices at each of them
    key = {}; [key.setdefault(tuple((V[k] * 1e5).round().astype(int)), []).append(k) for k in np.unique(F)]; of = {k: q for q, l in key.items() for k in l}; e = Counter()
    for t in F:
        for a, b in ((0, 1), (1, 2), (2, 0)): e[tuple(sorted((of[t[a]], of[t[b]])))] += 1
    return {q: key[q] for x, c in e.items() if c == 1 for q in x}
def onto(p, T, V):                                         # nearest point of the triangles T: corners and shares
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; best = (9., None, None); n = 24
    for i in range(n + 1):
        for j in range(n + 1 - i):
            u, w = i / n, j / n; d = np.linalg.norm(a * (1 - u - w) + b * u + c * w - p, axis=1); k = d.argmin()
            if d[k] < best[0]: best = (d[k], T[k], np.array([1 - u - w, u, w]))
    return best
def apply(F, PN, V0, W0, V, W):
    f = lambda n: F[[q.startswith(n) for q in PN]]; ax = np.array([-.085, 0]); th = lambda q: np.arctan2(q[1] - ax[1], q[0] - ax[0])
    A = [l for q, l in free(f('Boot.shaft'), V0).items() if .553 < q[2] / 1e5 < .57]; B = [l for q, l in free(f('Breeches.R'), V0).items() if q[2] / 1e5 < .57]; assert len(A) == len(B) == 11, (len(A), len(B))
    A.sort(key=lambda l: th(V0[l[0]])); B.sort(key=lambda l: th(V0[l[0]])); cost = [sum(np.linalg.norm(V0[A[i][0]] - V0[B[(i + s) % 11][0]]) for i in range(11)) for s in range(11)]; s = int(np.argmin(cost)); m = []
    for i in range(11):
        b = B[(i + s) % 11][0]; m.append(np.linalg.norm(V[A[i][0]] - V[b]) * 1000)
        for k in A[i]: V[k] = V[b]; W[k] = W[b]
    print('cuff ring onto breeches ring, moved mm', np.round(m).astype(int).tolist())
    for part, cloth in (('Band', 'Breeches.R'), ('Lining.breeches', 'Breeches.L')):
        T = f(cloth); d = []
        for k in np.unique(f(part)): q, t, r = onto(V0[k], T, V0); d.append(q); V[k] = V0[k] + r @ (V[t] - V0[t]); W[k] = r @ W[t]
        if part == 'Band': i = np.unique(f(part)); r = V0[i, :2] - ax; V[i, :2] += r / np.linalg.norm(r, axis=1)[:, None] * np.interp(V0[i, 2], [.74, .78], [.0045, 0])[:, None]      # the lower strap 4.5 mm wider: the cloth folds under it
        print(part, len(d), 'points, off the cloth mm', round(max(d) * 1000, 1))
def sockets(F, PN, V0, V, amount=.0065):                   # lower outer rim of the eye sockets inward and up: the opening gets smaller and slants down to the nose
    i = np.unique(F[[q == 'Skull' for q in PN]]); x = V0[i]; ax = np.abs(x[:, 0]); u, w = (ax - .032) / .0215, (x[:, 2] - 1.752) / .0225; e = np.hypot(u, w); s = (.60 * u - .80 * w) / np.maximum(e, .3); ss = lambda a, b, t: (lambda z: z * z * (3 - 2 * z))(np.clip((t - a) / (b - a), 0, 1))
    k = ss(-.15, .55, s) * ss(1.55, 1.10, e) * ss(.55, .85, e) * (x[:, 1] < -.055); V[i] += (k * amount)[:, None] * np.c_[-.60 * np.sign(x[:, 0]), np.zeros(len(i)), np.full(len(i), .80)]
    print('socket rims', int((k > .05).sum()), 'points, up to mm', round(float(k.max() * amount * 1000), 1)); [print('  ', (V0[a] * 1000).round(), 'k', k[n].round(2)) for n, a in enumerate(i) if k[n] > .3 and x[n, 0] < 0]
