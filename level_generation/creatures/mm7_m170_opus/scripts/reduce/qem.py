"""qem.py (reduction round 2026-12-23; from mm7_m274_opus/scripts/posed.py, with a ladder of targets in one pass): quadric collapse whose error is summed over many poses, for cloth that bends. A collapse in the rest pose alone takes the rows at knee and hip out of a skirt, and in the run it cuts
through what lies below it. Every kept vertex is an original one (half-edge collapse), so skin weights and texture coordinates stay exact."""
import heapq, numpy as np


def ladder(X, faces, targets, border=2.0, weight=None, seams=(), fixed=(), corners=None, U=None, tol=5 / 2048):
    """X: poses x vertices x 3; faces index the vertices; border: weight of the open edges; weight: per vertex, multiplies its triangles' error;
    seams: edges (pairs) where the texture is cut: their vertices move along the seam only, needed where the original texture stays in use; fixed: vertices that stay.
    corners, U: the texture vertex of every triangle corner and the coordinates of those vertices: the corners then follow every collapse exactly, a move that turns a triangle over in the atlas or straightens a chart's
    edge by more than tol is refused, and the triangles come back as texture vertices. Returns {count reached: (triangles, error so far, index of each triangle in `faces`: it keeps its texture island)} for the falling targets."""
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
    LB = None if corners is None else {i: [int(x) for x in corners[i]] for i in F}; key = (lambda l: tuple(U[l].round(6).tolist())) if LB else None; nb = {}; gone = {}
    if LB:
        cnt = {}
        for i, t in F.items():
            for j in range(3): a, b = sorted(((t[j], key(LB[i][j])), (t[(j + 1) % 3], key(LB[i][(j + 1) % 3])))); cnt[a, b] = cnt.get((a, b), 0) + 1
        for (a, b), c in cnt.items():
            if c == 1: nb.setdefault(a, set()).add(b); nb.setdefault(b, set()).add(a)
    def area(l): p, q, r = U[l[0]], U[l[1]], U[l[2]]; return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    def off(p, a, b): p, a, b = map(np.asarray, (p, a, b)); d = b - a; return float(np.linalg.norm(p - a - d * np.clip((p - a) @ d / max(d @ d, 1e-18), 0, 1)))
    def follow(u, v, both):
        """The new corners and chart edges of a collapse u -> v, or None."""
        to = {key(LB[i][F[i].index(u)]): LB[i][F[i].index(v)] for i in both}; new = {}; ends = []
        for i in at[u] - both:
            j = F[i].index(u); k = key(LB[i][j])
            if k not in to: return None
            l = list(LB[i]); l[j] = to[k]; a, b = area(LB[i]), area(l)
            if a * b < 0 or abs(b) < .02 * abs(a): return None
            new[i] = l
        for k, l in to.items():
            a, b = (u, k), (v, key(l)); n = nb.get(a)
            if not n: continue
            if b not in n or len(n) != 2: return None
            w, = n - {b}; pts = gone.get(frozenset((a, w)), []) + gone.get(frozenset((a, b)), []) + [k]
            if w == b or max(off(p, w[1], b[1]) for p in pts) > tol: return None
            ends.append((a, b, w, pts))
        return new, ends
    stamp = {v: 0 for v in at}; heap = []; fixed = set(fixed); out = {}; targets = sorted(targets, reverse=True); worst = 0.
    def snap():
        while targets and len(F) <= targets[0]: targets.pop(0); out[len(F)] = (np.array([(LB or F)[i] for i in sorted(F)], int).reshape(-1, 3), worst, np.array(sorted(F), int))
    snap()
    def push(u, v):
        for a, b in ((u, v), (v, u)): heapq.heappush(heap, (cost(a, b), a, b, stamp[a], stamp[b]))
    for e in edges: push(*e)
    while targets and heap:
        c, u, v, su, sv = heapq.heappop(heap)
        if u in fixed or u not in at or v not in at or stamp[u] != su or stamp[v] != sv: continue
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
        if LB:
            fw = follow(u, v, both)
            if fw is None: continue
            LB.update(fw[0])
            for a, b_, w_, pts in fw[1]: nb.pop(a); nb[b_].discard(a); nb[w_].discard(a); nb[b_].add(w_); nb[w_].add(b_); gone[frozenset((b_, w_))] = pts
            for i in both: del LB[i]
        for i in both:
            for x in F[i]: at[x].discard(i)
            del F[i]
        for i, t in new.items(): F[i] = t; at[v].add(i)
        if u in cut:
            w, = cut.pop(u) - {v}; cut[w].discard(u); cut[v].discard(u); cut[w].add(v); cut[v].add(w)
        del at[u]; Q[v] = Q[v] + Q[u]; stamp[v] += 1
        for x in ring(v): push(v, x)
        worst = max(worst, c); snap()
    out[len(F)] = (np.array([(LB or F)[i] for i in sorted(F)], int).reshape(-1, 3), worst, np.array(sorted(F), int))
    return out
