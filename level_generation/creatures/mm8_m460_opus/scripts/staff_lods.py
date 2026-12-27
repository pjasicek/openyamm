"""Far levels of the staff: collapses along edges (area-weighted quadrics) that never leave a part or its UV chart; every corner stays a corner of LOD0. work/staff_corners.npz -> work/staff_lods.npz (F, LOD1..LOD3)."""
import heapq
from collections import defaultdict
import numpy as np
import raster
W_ = raster.W_; z = np.load(W_ / 'staff_corners.npz'); X, U, F0, part = z['X'], z['U'], z['F'], z['part']; out = dict(F=F0); T0 = [tuple(int(i) for i in f) for f in F0]; place = np.unique(X.round(5), axis=0, return_inverse=True)[1].ravel()
def run(target):
    T = dict(enumerate(T0)); rep = {}; wedge = defaultdict(set); vf = defaultdict(set)                # a place holds several corners (UV seams, hard edges): the whole place moves, each corner to a corner of the other place in the same triangle fan
    for k, t in T.items(): [vf[place[i]].add(k) for i in t]
    pos = {p: X[np.flatnonzero(place == p)[0]] for p in np.unique(place)}; Q = defaultdict(lambda: np.zeros((4, 4))); nr = lambda t: np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]])
    for t in T.values():
        n = nr(t); a = np.linalg.norm(n)
        if a > 1e-14: n = n / a; pl = np.r_[n, -n @ X[t[0]]]; [Q[place[i]].__iadd__(np.outer(pl, pl) * a) for i in t]
    bd = defaultdict(list); [bd[tuple(sorted((place[t[i]], place[t[(i + 1) % 3]])))].append(t) for t in T.values() for i in range(3)]
    for (p, q), ts in bd.items():                          # open ends hold their ring: a plane across the border
        if len(ts) == 1 and p != q: e = pos[q] - pos[p]; m = np.cross(e, nr(ts[0])); L_ = np.linalg.norm(m); [Q[r].__iadd__(np.outer(pl, pl) * (e @ e) * 8) for pl in [np.r_[m, -m @ pos[p]] / L_] for r in (p, q)] if L_ > 1e-14 else 0
    pp = {place[i]: int(part[k]) for k, t in enumerate(T0) for i in t}; ring = defaultdict(int); rk = lambda p: (pp[p], round(float(pos[p][1]), 4)); [ring.__setitem__(rk(p), ring[rk(p)] + 1) for p in pp]
    root = {p: p for p in pp}
    def find(p):
        while root[p] != p: root[p] = root[root[p]]; p = root[p]
        return p
    for t in T.values(): a, b, c = (find(place[i]) for i in t); root[b] = a; root[find(place[t[2]])] = find(a)
    comp = defaultdict(list); [comp[find(p)].append(p) for p in pp]; fixed = {f(c, key=lambda p: pos[p][k]) for c in comp.values() for k in (0, 1) for f in (min, max)}      # every piece keeps its two ends and its width
    fixed |= {p for p in pp if pp[p] == 3}      # the blade stays whole
    def move(u, v):
        """corner map of u's place onto v's place, or None"""
        if u in fixed or pp[u] == 1 and (abs(pos[u][1] - pos[v][1]) > 1e-4 or ring[rk(u)] <= 4): return None      # the shaft only loses sides, never a ring
        both = vf[u] & vf[v]; mp = {}
        for k in both:
            a = next(i for i in T[k] if place[i] == u); b = next(i for i in T[k] if place[i] == v)
            if mp.setdefault(a, b) != b: return None
        new = {}
        for k in vf[u] - both:
            t = T[k]; a = next(i for i in t if place[i] == u)
            if a not in mp: return None
            s = tuple(mp[i] if i == a else i for i in t); n0, n1 = nr(t), nr(s)
            if np.linalg.norm(n1) < 1e-12 or n0 @ n1 < .35 * np.linalg.norm(n0) * np.linalg.norm(n1): return None
            A = lambda t: (U[t[1]] - U[t[0]])[0] * (U[t[2]] - U[t[0]])[1] - (U[t[1]] - U[t[0]])[1] * (U[t[2]] - U[t[0]])[0]
            if A(t) * A(s) <= 0: return None
            new[k] = s
        return both, new
    cost = lambda u, v: float(np.r_[pos[v], 1] @ Q[u] @ np.r_[pos[v], 1]) + 1e-9 * np.linalg.norm(pos[u] - pos[v]); nb = lambda u: {place[i] for k in vf[u] for i in T[k]} - {u}; st = defaultdict(int); hp = []
    push = lambda u: [heapq.heappush(hp, (cost(a, b), int(a), int(b), st[a], st[b])) for v in nb(u) for a, b in ((u, v), (v, u))]; [push(u) for u in list(vf)]
    while len(T) > target and hp:
        c, u, v, a, b = heapq.heappop(hp)
        if st[u] != a or st[v] != b or not vf[u] or v not in nb(u): continue
        r = move(u, v)
        if r is None: continue
        both, new = r
        for k in both: [vf[place[i]].discard(k) for i in T[k]]; T.pop(k)
        for k, s in new.items(): T[k] = s; vf[v].add(k)
        ring[rk(u)] -= 1; vf[u] = set(); Q[v] += Q[u]; st[u] += 1; st[v] += 1; push(v)
    return np.array([T[k] for k in sorted(T)])
for k, n in ((1, 500), (2, 240), (3, 120)): out[f'LOD{k}'] = run(n); print('staff LOD', k, 'wanted', n, 'got', len(out[f'LOD{k}']))
np.savez(W_ / 'staff_lods.npz', **out)
