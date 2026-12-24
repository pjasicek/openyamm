"""posed.py: quadric collapse whose error is summed over many poses, for cloth that bends. A collapse in the rest pose alone takes the rows at knee and hip out of a skirt, and in the run it cuts
through what lies below it. Every kept vertex is an original one (half-edge collapse), so skin weights and texture coordinates stay exact."""
import heapq, numpy as np


def collapse(X, faces, target, border=2.0, weight=None, seams=()):
    """X: poses x vertices x 3; faces index the vertices; border: weight of the open edges; weight: per vertex, multiplies its triangles' error;
    seams: edges (pairs) where the texture is cut: their vertices move along the seam only, needed where the original texture stays in use. Returns the kept triangles."""
    K = len(X); F = {i: tuple(int(x) for x in t) for i, t in enumerate(faces) if len(set(t)) == 3}; at = {}; Q = {}
    for i, t in F.items():
        for v in t: at.setdefault(v, set()).add(i)
    def cr(t): a, b, c = X[:, t[0]], X[:, t[1]], X[:, t[2]]; return np.cross(b - a, c - a)
    for v in at: Q[v] = np.zeros((K, 4, 4))
    def plane(n, p): h = np.concatenate([n, -(n * p).sum(1, keepdims=True)], 1); return h[:, :, None] * h[:, None]
    edges = {}
    for i, t in F.items():
        n = cr(t); a = np.linalg.norm(n, axis=1, keepdims=True); u = n / np.maximum(a, 1e-12); w = 1 if weight is None else float(np.mean(weight[list(t)])); q = plane(u, X[:, t[0]]) * (a[:, :, None] * .5 * w)
        for v in t: Q[v] += q
        for j in range(3): edges.setdefault(frozenset((t[j], t[(j + 1) % 3])), []).append((i, t[j], t[(j + 1) % 3], u, w))
    for e, l in edges.items():
        if len(l) == 1:
            _, a, b, u, w = l[0]; d = X[:, b] - X[:, a]; s = (d * d).sum(1); n = np.cross(d, u); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); q = plane(n, X[:, a]) * (s[:, None, None] * border * w); Q[a] += q; Q[b] += q
    def ring(v): return {x for i in at[v] for x in F[i]} - {v}
    def rim(v):
        c = {}
        for i in at[v]:
            for x in F[i]:
                if x != v: c[x] = c.get(x, 0) + 1
        return {x for x, k in c.items() if k == 1}
    def cost(u, v): h = np.concatenate([X[:, v], np.ones((K, 1))], 1); return float(np.einsum('ka,kab,kb->', h, Q[u] + Q[v], h)) / K + 1e-7 * float(((X[0, u] - X[0, v]) ** 2).sum())
    cut = {}
    for a, b in seams:
        if a in at and b in at: cut.setdefault(a, set()).add(b); cut.setdefault(b, set()).add(a)
    for a, b in {tuple(sorted(x)) for x in seams}:      # hold the seam's own line as well
        if a in at and b in at:
            for i in at[a] & at[b]: n = cr(F[i]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); e = X[:, b] - X[:, a]; s = (e * e).sum(1); m = np.cross(e, n); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12); q = plane(m, X[:, a]) * (s[:, None, None] * border * .5); Q[a] += q; Q[b] += q
    stamp = {v: 0 for v in at}; heap = []
    def push(u, v):
        for a, b in ((u, v), (v, u)): heapq.heappush(heap, (cost(a, b), a, b, stamp[a], stamp[b]))
    for e in edges: push(*e)
    while len(F) > target and heap:
        c, u, v, su, sv = heapq.heappop(heap)
        if u not in at or v not in at or stamp[u] != su or stamp[v] != sv: continue
        both = at[u] & at[v]; ru = rim(u)
        if not both or len(ring(u) & ring(v)) != len(both) or (ru and v not in ru): continue      # stays a surface; an edge vertex moves along the edge only
        if len(both) == 2 and ru: continue
        if u in cut and (v not in cut[u] or len(cut[u]) != 2): continue
        ok = True; new = {}
        for i in at[u] - both:
            t = tuple(v if x == u else x for x in F[i]); a, b = cr(F[i]), cr(t); s = (a * b).sum(1); l = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
            if s[0] <= .2 * l[0] or (s < 0).mean() > .1: ok = False; break
            new[i] = t
        if not ok: continue
        for i in both:
            for x in F[i]: at[x].discard(i)
            del F[i]
        for i, t in new.items(): F[i] = t; at[v].add(i)
        if u in cut:
            w, = cut.pop(u) - {v}; cut[w].discard(u); cut[v].discard(u); cut[w].add(v); cut[v].add(w)
        del at[u]; Q[v] = Q[v] + Q[u]; stamp[v] += 1
        for x in ring(v): push(v, x)
    return np.array([F[i] for i in sorted(F)])
