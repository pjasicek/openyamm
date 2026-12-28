"""qem2.py: edge collapse for the far levels of a figure made of many separate pieces. One heap over all pieces, the error of each piece times its own weight, a least number of triangles per piece.
Stiff pieces (one joint): the new vertex goes to the best place for the planes round it, so bones and rims keep their width. Bending pieces (cloth, sinew, boots): ends or middle of the edge, error summed over poses of
all clips, weights from the ends."""
import heapq; import numpy as np
L = lambda x: np.linalg.norm(x, axis=-1)
class Mesh:
    def __init__(s, P, F, lab, W, soft, PS, wt, least, comp_least=6, border=6., loose=None, crease=None):
        """P (n,3), F (m,3), lab (m) piece number, W (n,J) weights, soft (n) bends, PS (k,n,3) the posed places (k poses), wt/least per piece, F labels index them"""
        s.P = P.copy(); s.F = F.copy(); s.lab = lab; s.W = W.copy(); s.soft = soft; s.PS = PS.copy(); s.loose = loose if loose is not None else np.zeros(len(wt), bool); s.wt = wt; s.least = least; s.alive = np.ones(len(F), bool); s.cnt = np.bincount(lab, minlength=len(wt)); s.ver = np.zeros(len(P), int); K = len(PS)
        s.vf = [set() for _ in P]
        for i, t in enumerate(F): [s.vf[x].add(i) for x in t]
        X = s.PS; n = np.cross(X[:, F[:, 1]] - X[:, F[:, 0]], X[:, F[:, 2]] - X[:, F[:, 0]]); l = L(n); nu = n / np.maximum(l, 1e-20)[..., None]; A = l / 2; d = -(nu * X[:, F[:, 0]]).sum(-1); pl = np.concatenate([nu, d[..., None]], -1); Q = (A * wt[lab])[..., None, None] * pl[..., :, None] * pl[..., None, :]
        s.Q = np.zeros((K, len(P), 4, 4)); [np.add.at(s.Q, (slice(None), F[:, i]), Q) for i in range(3)]
        e = {}
        for f, t in enumerate(F):
            for i in range(3): x, y = t[i], t[(i + 1) % 3]; e.setdefault((min(x, y), max(x, y)), []).append(f)
        s.border = np.zeros(len(P), bool)
        for (x, y), fs in e.items():
            if len(fs) == 1:
                s.border[[x, y]] = 1; f = fs[0]; ed = X[:, y] - X[:, x]; m = np.cross(ed, nu[:, f]); m /= L(m)[:, None] + 1e-20; pp = np.concatenate([m, -(m * X[:, x]).sum(-1, keepdims=True)], -1); q = border * wt[lab[f]] * (L(ed) ** 2)[:, None, None] * pp[:, :, None] * pp[:, None, :]; s.Q[:, x] += q; s.Q[:, y] += q
            elif crease is not None and len(fs) == 2 and lab[fs[0]] != lab[fs[1]] and (crease[lab[fs[0]]] or crease[lab[fs[1]]]):      # the rim between cloth and lining keeps its outline
                for f in fs: ed = X[:, y] - X[:, x]; m = np.cross(ed, nu[:, f]); m /= L(m)[:, None] + 1e-20; pp = np.concatenate([m, -(m * X[:, x]).sum(-1, keepdims=True)], -1); q = border * wt[lab[fs]].max() * (L(ed) ** 2)[:, None, None] * pp[:, :, None] * pp[:, None, :]; s.Q[:, x] += q; s.Q[:, y] += q
        par = np.arange(len(P))
        def find(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        for t in F: a = find(t[0]); par[find(t[1])] = a; par[find(t[2])] = a
        s.comp = np.array([find(x) for x in range(len(P))]); s.cc = {}; 
        for t in F: s.cc[s.comp[t[0]]] = s.cc.get(s.comp[t[0]], 0) + 1
        s.cl = {c: comp_least for c in s.cc}; [s.cl.__setitem__(s.comp[x], 2) for x in np.flatnonzero(s.border)]; s.n = len(F); s.heap = []; s.scale = np.maximum(L(np.ptp(P, 0)), 1e-9)
        for a, b in e: s.push(a, b)
    def places(s, a, b):
        if s.soft[a] or s.soft[b]:
            if s.border[a] and not s.border[b]: T = (0.,)
            elif s.border[b] and not s.border[a]: T = (1.,)
            else: T = (0., .5, 1.)
            return [((1 - t) * s.PS[:, a] + t * s.PS[:, b], (1 - t) * s.P[a] + t * s.P[b], t) for t in T]
        o = []; q = s.Q[0, a] + s.Q[0, b]; m = (s.P[a] + s.P[b]) / 2; l = L(s.P[a] - s.P[b]); A = q[:3, :3] + np.eye(3) * (np.trace(q[:3, :3]) * 2e-3 + 1e-18); x = np.linalg.solve(A, -q[:3, 3] + (A - q[:3, :3]) @ m)
        if L(x - m) < 1.2 * l + .002: o.append((np.repeat(x[None], len(s.PS), 0), x, .5))
        if not o: o = [(np.repeat(x[None], len(s.PS), 0), x, t) for t, x in ((0., s.P[a]), (.5, m), (1., s.P[b]))]
        return o
    def cand(s, a, b):
        E = s.vf[a] & s.vf[b]
        if not E: return None
        lo = s.loose[s.lab[next(iter(E))]]
        if not lo and len(E) >= 2 and s.border[a] and s.border[b]: return None
        nb = lambda x: {w for f in s.vf[x] for w in s.F[f]} - {a, b}
        if not lo and nb(a) & nb(b) != {int(w) for f in E for w in s.F[f]} - {a, b}: return None
        c = s.comp[a]
        if s.cc[c] - len(E) < s.cl[c]: return None
        for f in E:
            if s.cnt[s.lab[f]] - 1 < s.least[s.lab[f]]: return None
        mv = np.array([f for f in (s.vf[a] | s.vf[b]) - E]); 
        if not len(mv): return None
        t = s.F[mv]; at = (t == a) | (t == b); p0 = s.P[t]; n0 = np.cross(p0[:, 1] - p0[:, 0], p0[:, 2] - p0[:, 0]); l0 = L(n0); best = None; q = s.Q[:, a] + s.Q[:, b]
        for XP, x, tt in s.places(a, b):
            h = np.concatenate([XP, np.ones((len(XP), 1))], 1); e = np.einsum('ki,kij,kj->k', h, q, h); cost = max(0., float(e.mean() + .2 * e.max())) + 1e-13 * L(s.P[a] - s.P[b])
            if best is not None and cost >= best[0]: continue
            p1 = np.where(at[..., None], x, p0); n1 = np.cross(p1[:, 1] - p1[:, 0], p1[:, 2] - p1[:, 0]); l1 = L(n1)
            if ((n0 * n1).sum(1) < .2 * l0 * l1).any() or (l1 < 1e-9).any(): continue
            ed = sum(((p1[:, i] - p1[:, (i + 1) % 3]) ** 2).sum(1) for i in range(3)); e0 = sum(((p0[:, i] - p0[:, (i + 1) % 3]) ** 2).sum(1) for i in range(3))
            if (3.46 * l1 / ed < np.minimum(.06, .8 * 3.46 * l0 / e0)).any(): continue
            best = (cost, XP, x, tt)
        return best
    def push(s, a, b):
        c = s.cand(a, b)
        if c: heapq.heappush(s.heap, (c[0], int(a), int(b), int(s.ver[a]), int(s.ver[b])))
    def run(s, target):
        cost = 0
        while s.n > target and s.heap:
            c0, a, b, va, vb = heapq.heappop(s.heap)
            if va != s.ver[a] or vb != s.ver[b] or not s.vf[a] or not s.vf[b]: continue
            c = s.cand(a, b)
            if c is None: continue
            if c[0] > c0 * 1.001 + 1e-16: heapq.heappush(s.heap, (c[0], a, b, va, vb)); continue
            cost, XP, x, t = c; E = s.vf[a] & s.vf[b]
            for f in E: s.alive[f] = 0; s.cnt[s.lab[f]] -= 1; s.cc[s.comp[a]] -= 1; s.n -= 1; [s.vf[w].discard(f) for w in s.F[f]]
            for f in s.vf[b]: s.F[f][s.F[f] == b] = a; s.vf[a].add(f)
            if s.loose[s.lab[next(iter(E))]]:                    # crumbled sculpt: faces that came to lie on each other go
                seen = {}
                for f in list(s.vf[a]):
                    k = tuple(sorted(s.F[f]))
                    if k in seen:
                        g = seen.pop(k)
                        for h in (f, g) if (np.cross(*(s.P[s.F[f][1:]] - s.P[s.F[f][0]])) @ np.cross(*(s.P[s.F[g][1:]] - s.P[s.F[g][0]]))) < 0 else (f,): s.alive[h] = 0; s.cnt[s.lab[h]] -= 1; s.cc[s.comp[a]] -= 1; s.n -= 1; [s.vf[w].discard(h) for w in s.F[h]]
                    else: seen[k] = f
            s.vf[b] = set(); s.P[a] = x; s.PS[:, a] = XP; s.W[a] = (1 - t) * s.W[a] + t * s.W[b]; s.Q[:, a] += s.Q[:, b]; s.border[a] |= s.border[b]; s.soft[a] |= s.soft[b]; ring = {int(w) for f in s.vf[a] for w in s.F[f]} - {a}; s.ver[a] += 1
            for w in ring: s.push(a, w)
        return cost
    def result(s):
        f = s.F[s.alive]; u, i = np.unique(f, return_inverse=True); return s.P[u], i.reshape(-1, 3), s.lab[s.alive], s.W[u], u
