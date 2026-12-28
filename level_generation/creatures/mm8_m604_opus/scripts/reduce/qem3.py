"""qem3.py: edge collapse of a skinned figure. The error of a new vertex is measured in K posed frames; its place is the best one for all of them at once: the posed quadrics are pulled back into the rest pose through the vertex's own
skinning matrix, so bending limbs keep their width too. Weights are blended along the edge. One heap over all pieces; weight and least number of triangles per piece."""
import heapq
import numpy as np
L = lambda x: np.linalg.norm(x, axis=-1)
class Mesh:
    def __init__(s, P, F, lab, W, SK, wt, least, border=6., vw=None, pinch=()):
        """P (n,3) rest places, F, lab (faces: piece number), W (n,J) weights, SK (K,J,3,4) skinning matrices per pose, wt / least per piece, vw (m) extra weight per face"""
        s.pinch = set(pinch); s.P = P.copy(); s.F = F.copy(); s.lab = lab; s.SK = SK; s.W = [(np.flatnonzero(w), w[w > 0]) for w in W]; s.NJ = W.shape[1]; s.K = len(SK); s.least = least; s.alive = np.ones(len(F), bool); s.cnt = np.bincount(lab, minlength=len(wt)); s.ver = np.zeros(len(P), int); s.n = len(F); s.heap = []
        s.vf = [set() for _ in P]
        for i, t in enumerate(F): [s.vf[x].add(i) for x in t]
        fw = wt[lab] * (1 if vw is None else vw); X = np.stack([np.einsum('vj,jab,vb->va', W, k, np.c_[P, np.ones(len(P))]) for k in SK]); n = np.cross(X[:, F[:, 1]] - X[:, F[:, 0]], X[:, F[:, 2]] - X[:, F[:, 0]]); l = L(n); nu = n / np.maximum(l, 1e-20)[..., None]; pl = np.concatenate([nu, -(nu * X[:, F[:, 0]]).sum(-1)[..., None]], -1); Q = (l / 2 * fw)[..., None, None] * pl[..., :, None] * pl[..., None, :]
        s.X = X.copy(); s.chk = np.unique(np.linspace(1, s.K - 1, 7).astype(int)); s.Q = np.zeros((s.K, len(P), 4, 4)); [np.add.at(s.Q, (slice(None), F[:, i]), Q) for i in range(3)]; e = {}
        for f, t in enumerate(F):
            for i in range(3): x, y = t[i], t[(i + 1) % 3]; e.setdefault((min(x, y), max(x, y)), []).append(f)
        s.border = np.zeros(len(P), bool)
        for (x, y), fs in e.items():
            if len(fs) == 1:
                s.border[[x, y]] = 1; f = fs[0]; ed = X[:, y] - X[:, x]; m = np.cross(ed, nu[:, f]); m /= L(m)[:, None] + 1e-20; pp = np.concatenate([m, -(m * X[:, x]).sum(-1, keepdims=True)], -1); q = border * fw[f] * (L(ed) ** 2)[:, None, None] * pp[:, :, None] * pp[:, None, :]; s.Q[:, x] += q; s.Q[:, y] += q
        par = np.arange(len(P))
        def find(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        for t in F: a = find(t[0]); par[find(t[1])] = a; par[find(t[2])] = a
        s.comp = np.array([find(x) for x in range(len(P))]); s.cc = {}
        for t in F: c = s.comp[t[0]]; s.cc[c] = s.cc.get(c, 0) + 1
        s.cl = {c: 4 for c in s.cc}; [s.cl.__setitem__(s.comp[x], 2) for x in np.flatnonzero(s.border)]
        for a, b in e: s.push(a, b)
    def mix(s, a, b, t):
        if t <= 0: return s.W[a]
        if t >= 1: return s.W[b]
        w = np.zeros(s.NJ); w[s.W[a][0]] += (1 - t) * s.W[a][1]; w[s.W[b][0]] += t * s.W[b][1]; j = np.flatnonzero(w > .004); j = j[np.argsort(-w[j])[:4]]; return j, w[j] / w[j].sum()
    def cand(s, a, b):
        E = s.vf[a] & s.vf[b]
        if not E: return None
        if len(E) >= 2 and s.border[a] and s.border[b]: return None
        nb = lambda x: {int(w) for f in s.vf[x] for w in s.F[f]} - {a, b}
        if nb(a) & nb(b) != {int(w) for f in E for w in s.F[f]} - {a, b} and not (s.pinch and all(s.lab[f] in s.pinch for f in s.vf[a] | s.vf[b])): return None      # pieces in pinch may close a tunnel (tendons over an open cheek)
        c = s.comp[a]
        if s.cc[c] - len(E) < s.cl[c]: return None
        for f in E:
            if s.cnt[s.lab[f]] - 1 < s.least[s.lab[f]]: return None
        mv = np.array(list((s.vf[a] | s.vf[b]) - E), int)
        if not len(mv): return None
        t = s.F[mv]; at = (t == a) | (t == b); p0 = s.P[t]; n0 = np.cross(p0[:, 1] - p0[:, 0], p0[:, 2] - p0[:, 0]); l0 = L(n0); q = s.Q[:, a] + s.Q[:, b]; ed0 = ((p0 - np.roll(p0, 1, 1)) ** 2).sum((1, 2)); pa, pb = s.P[a], s.P[b]; d = pb - pa; l = max(float(L(d)), 1e-9); fix = 0. if s.border[a] and not s.border[b] else 1. if s.border[b] and not s.border[a] else None; best = None; opts = [(pa, 0.), (pb, 1.), ((pa + pb) / 2, .5)] if fix is None else [(pa, 0.) if fix == 0 else (pb, 1.)]
        pull = lambda w: (lambda M: np.einsum('kai,kab,kbj->ij', M, q, M))(np.concatenate([np.einsum('j,kjab->kab', w[1], s.SK[:, w[0]]), np.tile([[[0., 0, 0, 1]]], (s.K, 1, 1))], 1))
        w = s.mix(a, b, .5 if fix is None else fix); H = pull(w); m = (pa + pb) / 2 if fix is None else opts[0][0]; A = H[:3, :3] + np.eye(3) * (np.trace(H[:3, :3]) * 1e-3 + 1e-18); x = np.linalg.solve(A, -H[:3, 3] + (A - H[:3, :3]) @ m); o = []
        if L(x - m) < 1.0 * l: tt = float(np.clip((x - pa) @ d / l ** 2, 0, 1)) if fix is None else fix; o.append((x, tt, s.mix(a, b, tt)))
        o += [(x_, t_, s.mix(a, b, t_)) for x_, t_ in opts]
        for x, tt, w in o:
            h = np.r_[x, 1]; M = np.einsum('j,kjab,b->ka', w[1], s.SK[:, w[0]], h); h = np.c_[M, np.ones(s.K)]; e = np.einsum('ki,kij,kj->k', h, q, h); cost = max(0., float(e.mean() + .3 * e.max())) + 1e-13 * l
            if best is not None and cost >= best[0]: continue
            p1 = np.where(at[..., None], x, p0); n1 = np.cross(p1[:, 1] - p1[:, 0], p1[:, 2] - p1[:, 0]); l1 = L(n1)
            if ((n0 * n1).sum(1) < .25 * l0 * l1).any() or (l1 < 1e-9).any(): continue
            if (3.46 * l1 / ((p1 - np.roll(p1, 1, 1)) ** 2).sum((1, 2)) < np.minimum(.07, .8 * 3.46 * l0 / ed0)).any(): continue
            q0 = s.X[s.chk][:, t]; q1 = np.where(at[None, ..., None], M[s.chk][:, None, None], q0); m0 = np.cross(q0[:, :, 1] - q0[:, :, 0], q0[:, :, 2] - q0[:, :, 0]); m1 = np.cross(q1[:, :, 1] - q1[:, :, 0], q1[:, :, 2] - q1[:, :, 0])      # nor may a face turn over in a fist or a bent knee
            if ((m0 * m1).sum(2) < .05 * L(m0) * L(m1)).any(): continue
            best = (cost, x, w)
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
            cost, x, w = c; E = s.vf[a] & s.vf[b]
            for f in E: s.alive[f] = 0; s.cnt[s.lab[f]] -= 1; s.cc[s.comp[a]] -= 1; s.n -= 1; [s.vf[v].discard(f) for v in s.F[f]]
            for f in s.vf[b]: s.F[f][s.F[f] == b] = a; s.vf[a].add(f)
            s.vf[b] = set(); by = {}
            if s.pinch:
                for f in list(s.vf[a]):                      # two faces on the same three points: back to back both go, twice the same one goes
                    k = frozenset(int(v) for v in s.F[f]); o = by.pop(k, None)
                    if o is None: by[k] = f; continue
                    r_ = [int(v) for v in s.F[o]]; i = r_.index(int(s.F[f][0])); gone = (f,) if r_[(i + 1) % 3] == int(s.F[f][1]) else (f, o)
                    if len(gone) == 1: by[k] = o
                    for q_ in gone: s.alive[q_] = 0; s.cnt[s.lab[q_]] -= 1; s.cc[s.comp[a]] -= 1; s.n -= 1; [s.vf[v].discard(q_) for v in s.F[q_]]
            s.P[a] = x; s.W[a] = w; s.X[:, a] = np.einsum('j,kjab,b->ka', w[1], s.SK[:, w[0]], np.r_[x, 1]); s.Q[:, a] += s.Q[:, b]; s.border[a] |= s.border[b]; s.ver[a] += 1
            for v in {int(v) for f in s.vf[a] for v in s.F[f]} - {a}: s.push(a, v)
        return cost
    def result(s):
        f = s.F[s.alive]; u, i = np.unique(f, return_inverse=True); w = np.zeros((len(u), s.NJ))
        for r, x in enumerate(u): w[r, s.W[x][0]] = s.W[x][1]
        return s.P[u], i.reshape(-1, 3), s.lab[s.alive], w
