"""Open edges of the game mesh at places where it should be closed: welds equal positions, lists edges with one face, and the long ones that pass over other vertices (T-junctions, black slits when posed)."""
from play import *
from collections import Counter, defaultdict
q = np.round(V, 2); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); T = inv[F]; e = np.sort(np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1); c = Counter(map(tuple, e)); op = [k for k, n in c.items() if n == 1 and k[0] != k[1]]
part = {}
for t, l in zip(T, lab[:len(T)] if len(lab) >= len(T) else [0] * len(T)): part.update({int(x): l for x in t})
ov = np.array(sorted({x for k in op for x in k})); hits = []
for a, b in op:
    p, d = u[a], u[b] - u[a]; L = np.linalg.norm(d); w = u[ov] - p; t = w @ d / L ** 2; r = np.linalg.norm(w - t[:, None] * d, axis=1); h = ov[(t > .02) & (t < .98) & (r < 2.5)]
    if len(h): hits.append((round(L, 1), part.get(a), u[a].tolist(), u[b].tolist(), len(h)))
print('open edges', len(op), Counter(part.get(a) for a, b in op)); print('T-junctions', len(hits)); [print(h) for h in sorted(hits, key=lambda h: str(h[1]))]
from collections import defaultdict as dd
grp = dd(list); [grp[int(k)].append(i) for i, k in enumerate(inv[:len(v)])]; nv = len(v); D0 = np.zeros((nv, len(ids))); np.add.at(D0, (np.repeat(np.arange(nv), 4), joints.ravel().astype(int)), weights.ravel())
bad = [(max(np.abs(D0[g_] - D0[g_[0]]).sum(1)), g_) for g_ in grp.values() if len(g_) > 1]; bad = sorted([b for b in bad if b[0] > .02], key=lambda b: -b[0]); print('places whose copies have different weights', len(bad)); [print(round(b[0], 2), V[b[1][0]].round().tolist(), len(b[1])) for b in bad[:30]]
adj = dd(set); [(adj[a_].add(b_), adj[b_].add(a_)) for a_, b_ in op]; seen = set()
for s_ in list(adj):
    if s_ in seen: continue
    st, comp = [s_], []
    while st:
        x = st.pop()
        if x in seen: continue
        seen.add(x); comp.append(x); st += adj[x] - seen
    print('open loop', len(comp), 'from', u[comp].min(0).round().tolist(), 'to', u[comp].max(0).round().tolist())
