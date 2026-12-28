"""Mesh tools of the Claude round: clip along a field, thin by half edge collapses, boundary loops, hems with thickness, wool rolls, patches laid on a surface."""
import heapq
from collections import defaultdict
import numpy as np
from mh import *
import fast
def tri_normals(X, F): n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); N = np.zeros_like(X); [np.add.at(N, F[:, i], n) for i in range(3)]; return unit(N)
class Mesh:
    """X points, A further columns (smooth normal 3, weights ...), F triangles"""
    def __init__(s, X, A, F): s.X, s.A, s.F = np.asarray(X, float), np.asarray(A, float), np.asarray(F, int)
    def compact(s): u, i = np.unique(s.F, return_inverse=True); return Mesh(s.X[u], s.A[u], i.reshape(-1, 3))
    def clip(s, d, snap=.22):
        """keeps where d > 0; cut points lie on the edges, points nearer than `snap` of an edge move onto the line"""
        X, A, d = s.X.copy(), s.A.copy(), np.array(d, float); E = np.unique(np.sort(np.vstack([s.F[:, [0, 1]], s.F[:, [1, 2]], s.F[:, [2, 0]]]), 1), axis=0); a, b = E.T; k = d[a] * d[b] < 0; a, b = a[k], b[k]; t = d[a] / (d[a] - d[b]); best = {}
        for i, j, q in zip(a, b, t):
            if q < snap: best[i] = min(best.get(i, (1, 0, 0)), (q, i, j))
            if q > 1 - snap: best[j] = min(best.get(j, (1, 0, 0)), (1 - q, j, i))
        for i, (q, _, j) in best.items():
            if abs(X[i, 0]) < 1e-7 and abs(X[j, 0]) > 1e-7: continue
            X[i] = s.X[i] + q * (s.X[j] - s.X[i]); A[i] = s.A[i] + q * (s.A[j] - s.A[i]); d[i] = 0
        new = {}; XX, AA = list(X), list(A)
        def cut(i, j):
            k = (min(i, j), max(i, j))
            if k not in new: q = d[i] / (d[i] - d[j]); new[k] = len(XX); XX.append(X[i] + q * (X[j] - X[i])); AA.append(A[i] + q * (A[j] - A[i]))
            return new[k]
        out = []
        for f in s.F:
            p = []; g = [d[i] for i in f]
            if max(g) <= 0: continue
            for q in range(3):
                i, j = f[q], f[(q + 1) % 3]
                if d[i] >= 0: p.append(i)
                if d[i] * d[j] < 0: p.append(cut(i, j))
            out += [[p[0], p[q], p[q + 1]] for q in range(1, len(p) - 1)]
        return Mesh(XX, AA, out).compact()
def loops(F):
    """directed boundary loops (order as the faces run)"""
    E = {}; [E.__setitem__((a, b), 1) for f in F for a, b in zip(f, (f[1], f[2], f[0]))]; nx = defaultdict(list); [nx[a].append(b) for a, b in E if (b, a) not in E]; o = []
    while nx:
        s = next(iter(nx)); L = [s]; c = s
        while True:
            q = nx[c].pop(); nx.pop(c) if not nx[c] else None
            if q == s or q not in nx: break
            L.append(q); c = q
        o.append(np.array(L))
    return o
def thin(X, T, lock, wt, target_, mid=(), flat=.35):
    """half edge collapses until target_ triangles are left (as in the accepted women's low.py)"""
    T = [[int(q) for q in t] for t in T]; al = [True] * len(T); vt = defaultdict(set); [vt[i].add(k) for k, t in enumerate(T) for i in t]; Q = defaultdict(lambda: np.zeros((4, 4))); wt = np.asarray(wt); lock, mid = set(lock), set(mid)
    def pl(t): n = np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]]); a = np.linalg.norm(n); return n / (a + 1e-18), a / 2
    ec = defaultdict(list)
    for t in T:
        n, a = pl(t); p = np.r_[n, -n @ X[t[0]]]; q = np.outer(p, p) * a; [Q.__setitem__(i, Q[i] + q) for i in t]; [ec[min(x, y), max(x, y)].append((x, y, n)) for x, y in zip(t, t[1:] + t[:1])]
    bd = set()
    for (a, b), l in ec.items():
        if len(l) == 1:
            x, y, n = l[0]; e = X[y] - X[x]; m = np.cross(e, n); m /= np.linalg.norm(m) + 1e-18; p = np.r_[m, -m @ X[x]]; q = np.outer(p, p) * (e @ e) * 12; Q[a] = Q[a] + q; Q[b] = Q[b] + q; bd |= {a, b}
    ver = defaultdict(int); hp = []; nb = lambda i: {j for k in vt[i] for j in T[k]} - {i}
    def cost(a, b): p = np.r_[X[b], 1.]; l = X[a] - X[b]; return (max(p @ (Q[a] + Q[b]) @ p, 0) + 2.2e-6 * (l @ l) * wt[a] ** .5 * .012) * wt[a]
    def push(a, b):
        if a in lock or (a in mid and b not in mid) or (a in bd and b not in bd): return
        heapq.heappush(hp, (cost(a, b), a, b, ver[a], ver[b]))
    [(push(a, b), push(b, a)) for a, b in ec]; n = len(T)
    while n > target_ and hp:
        c, a, b, x, y = heapq.heappop(hp)
        if ver[a] != x or ver[b] != y or not vt[a] or not vt[b]: continue
        sh = vt[a] & vt[b]
        if not sh or len(nb(a) & nb(b)) != len(sh) or (a in bd and len(sh) != 1): continue
        ok = True
        for k in vt[a] - sh:
            t = T[k]; n0, a0 = pl(t); t2 = [b if i == a else i for i in t]; n1, a1 = pl(t2); L = max(np.sum((X[t2[i]] - X[t2[i - 1]]) ** 2) for i in range(3))
            if n0 @ n1 < flat or a1 < .055 * L: ok = False; break
        if not ok: continue
        for k in sh: al[k] = False; n -= 1; [vt[i].discard(k) for i in T[k]]
        for k in list(vt[a]): T[k] = [b if i == a else i for i in T[k]]; vt[b].add(k)
        vt[a] = set(); Q[b] = Q[b] + Q[a]; ver[b] += 1; ver[a] += 1; [(push(b, j), push(j, b)) for j in nb(b)]
    return np.array([t for t, o in zip(T, al) if o])
def thin_sym(m, n, wt=None, lock=(), swap=None, flat=.35):
    """thins her left half of a symmetric mesh and mirrors it; swap: order of the weight columns for the other side"""
    X = m.X; T = m.F[(X[m.F][:, :, 0] > -1e-7).all(1)]; mid = np.nonzero(np.abs(X[:, 0]) < 1e-7)[0]; wt = np.ones(len(X)) if wt is None else wt; T = thin(X, T, lock, wt, n // 2, mid, flat); return mirror(Mesh(X, m.A, T).compact(), swap)
def mirror(m, swap):
    on = np.abs(m.X[:, 0]) < 1e-6; X, A = m.X.copy(), m.A; X[on, 0] = 0; k = len(X); mp = np.where(on, np.arange(k), 0); mp[~on] = k + np.arange((~on).sum()); A2 = A[~on].copy(); A2[:, 0] *= -1; A2[:, 3:] = A2[:, 3:][:, swap]; return Mesh(np.vstack([X, X[~on] * [-1, 1, 1]]), np.vstack([A, A2]), np.vstack([m.F, mp[m.F][:, ::-1]]))
def join(*ms):
    n, X, A, F = 0, [], [], []
    for m in ms: X.append(m.X); A.append(m.A); F.append(m.F + n); n += len(m.X)
    return Mesh(np.vstack(X), np.vstack(A), np.vstack(F))
def hem(m, L, thick, deep, flare=0., thin=False):
    """closes the open edge L of a cloth: over the edge and `deep` metres back up inside; the cloth gets a thickness there"""
    X, N = m.X, m.A[:, :3]; k = len(L); p = X[L]; t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)); n = unit(N[L] - t * (N[L] * t).sum(1)[:, None]); inw = np.cross(n, t); b = len(X)      # faces run with the loop: the cloth lies on its left
    a = p - n * thick; c = p - n * (thick + flare) + inw * deep; A1, A2 = m.A[L].copy(), m.A[L].copy(); A1[:, :3] = unit(-inw - .3 * n); A2[:, :3] = -n; F = []
    if thin: return Mesh(np.vstack([X, c]), np.vstack([m.A, A2]), np.vstack([m.F, [q for i in range(k) for j in [(i + 1) % k] for q in ([L[j], L[i], b + i], [L[j], b + i, b + j])]]))      # a roll covers the edge: the lining starts at it
    for i in range(k): j = (i + 1) % k; F += [[L[j], L[i], b + i], [L[j], b + i, b + j], [b + j, b + i, b + k + i], [b + j, b + k + i, b + k + j]]
    return Mesh(np.vstack([X, a, c]), np.vstack([m.A, A1, A2]), np.vstack([m.F, F]))
def lid(m, L, skin, deep, over=0., thick=.0032, most=.060, sink=.005, torn=False):
    """closes the open edge L of a cloth for good: from the edge (`over` metres outside it, under a roll) `deep` metres back up and in until it lies `sink` under the skin.
    skin: (points, triangles). Same number of triangles as a lining, but nothing can be seen past it. torn: a torn edge, the inner ring runs level"""
    import fast
    X, N = m.X, m.A[:, :3]; k = len(L); p = X[L]; t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)); n = unit(N[L] - t * (N[L] * t).sum(1)[:, None]); inw = np.cross(n, t); b = len(X)
    sm = lambda q, r=2: q if r == 0 else sm((np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4, r - 1)
    if torn: inw = np.tile([0, 0, 1.], (k, 1)); base = p.copy(); base[:, 2] = p[:, 2].max()
    else: base = p
    ns = unit(sm(n, 4)); c0 = base + unit(sm(inw, 3)) * deep; d = fast.cast(c0 + ns * .004, -ns, *skin, far=False) - .004; ok = np.isfinite(d) & (d < most); d = np.where(ok, d, np.nan)
    if ok.any(): i = np.arange(k); d = np.where(ok, d, np.interp(i, i[ok], d[ok], period=k))
    else: d = np.full(k, .02)
    d = np.maximum(d, np.maximum(np.roll(d, 1), np.roll(d, -1)) * .85) + sink; c = c0 - ns * d[:, None]; a = p - inw * over - n * (.0005 if over else 0); A2 = m.A[L].copy(); A2[:, :3] = unit(-n * .3 - inw); A1 = A2.copy(); F = []
    for i in range(k): j = (i + 1) % k; F += [[b + j, b + i, b + k + i], [b + j, b + k + i, b + k + j]]
    print('  lid', k, 'to the skin mm', round(1000 * float(np.nanmin(d))), round(1000 * float(np.nanmax(d))), 'without skin', int((~ok).sum())); return Mesh(np.vstack([X, a, c]), np.vstack([m.A, A1, A2]), np.vstack([m.F, F]))
def resample(p, step, closed=True, n=None):
    """points at equal steps along a line; returns points and (index, share) to carry attributes along"""
    q = np.vstack([p, p[:1]]) if closed else p; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = n or max(3, int(round(s[-1] / step))); u = np.linspace(0, s[-1], n + 1)[:-1] if closed else np.linspace(0, s[-1], n + 1); i = np.clip(np.searchsorted(s, u, 'right') - 1, 0, len(q) - 2); t = (u - s[i]) / np.maximum(s[i + 1] - s[i], 1e-12); return i, (i + 1) % len(p), t, u, s[-1]
def roll(p, A, w, h, prof, step=.024, closed=True, rng=None, wob=.0, sink=.003, side=0., wobh=None):
    """a wool roll laid over the line p (points of a cloth edge with attributes A): prof: (across -1..1, height 0..1) from the skin side to the cloth side; w, h: half width and height, numbers or functions of the points"""
    i, j, t, u, S = resample(p, step, closed); T = t[:, None]; q = p[i] * (1 - T) + p[j] * T; a = A[i] * (1 - T) + A[j] * T; k = len(q); f = (lambda x: np.roll(x, -1, 0) - np.roll(x, 1, 0)) if closed else (lambda x: np.gradient(x, axis=0)); d = unit(f(q)); n = unit(a[:, :3] - d * (a[:, :3] * d).sum(1)[:, None]); c = np.cross(n, d); w = np.asarray(w(q) if callable(w) else np.full(k, w)); h = np.asarray(h(q) if callable(h) else np.full(k, h)); m = len(prof); X, B, F = [], [], []
    e = np.clip(rng.normal(0, wob, (k, m)), -2 * wob, 2 * wob) if wob else np.zeros((k, m)); eh = np.zeros((k, m)) if wobh is None else np.clip(rng.normal(0, wobh, (k, 1)), -2 * wobh, 2 * wobh) * np.ones((1, m)); e[:, 1:-1] *= .35; e[:, 0] *= .5; e[:, -1] = np.abs(e[:, -1]) * 1.6 - wob * .6      # tufts: long and short tongues on the side of the cloth
    for g, (y, z) in enumerate(prof): r = 1 + e[:, g]; X.append(q + c * ((y * r + side) * w)[:, None] + n * (z * h * (1 + eh[:, g]) - sink)[:, None]); v = a.copy(); v[:, :3] = unit(c * y + n * (.25 + z)); B.append(v)
    X = np.stack(X, 1).reshape(-1, 3); B = np.stack(B, 1).reshape(k * m, -1)
    for i in range(k if closed else k - 1):
        for g in range(m - 1): a_, b_, c_, d_ = i * m + g, ((i + 1) % k) * m + g, ((i + 1) % k) * m + g + 1, i * m + g + 1; F += [[a_, b_, c_], [a_, c_, d_]]
    if not closed: F += [[0, g, g + 1] for g in range(1, m - 1)] + [[(k - 1) * m, (k - 1) * m + g + 1, (k - 1) * m + g] for g in range(1, m - 1)]
    M_ = Mesh(X, B, F); nn = tri_normals(M_.X, M_.F); M_.F = M_.F[:, ::-1] if (nn * B[:, :3]).sum() < 0 else M_.F; return M_
class Surface:
    """a mesh to lay things on: nearest point with normal and attributes"""
    def __init__(s, m): s.m = m
    def ray(s, o, d): t = fast.cast(o, np.broadcast_to(d, o.shape), s.m.X, s.m.F, far=False); return t
    def at(s, p):
        from scipy.spatial import cKDTree
        if not hasattr(s, 'T'): c = s.m.X[s.m.F].mean(1); s.T = cKDTree(c)
        k = min(12, len(s.m.F)); _, idx = s.T.query(p, k); best = np.full(len(p), 9.); P_ = np.zeros((len(p), 3)); A_ = np.zeros((len(p), s.m.A.shape[1]))
        for g in range(k):
            f = s.m.F[idx[:, g]]; a, b, c = (s.m.X[f[:, i]] for i in range(3)); q, bc = closest(p, a, b, c); d = np.linalg.norm(q - p, axis=1); w = d < best - 1e-9; best[w] = d[w]; P_[w] = q[w]; A_[w] = (s.m.A[f] * bc[:, :, None]).sum(1)[w]
        A_[:, :3] = unit(A_[:, :3]); return P_, A_, best
def closest(p, a, b, c):
    """closest point on triangles (vectorised, by projection and edge clamps)"""
    ab, ac, ap = b - a, c - a, p - a; d00, d01, d11, d20, d21 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1), (ap * ab).sum(1), (ap * ac).sum(1); den = np.maximum(d00 * d11 - d01 ** 2, 1e-18); v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; bc = np.stack([1 - v - w, v, w], 1); out = (bc < 0).any(1); Q = (np.stack([a, b, c], 1) * bc[:, :, None]).sum(1); best = np.where(out, 9., np.linalg.norm(Q - p, axis=1))
    for i, j, x, y in ((0, 1, a, b), (1, 2, b, c), (2, 0, c, a)):
        e = y - x; t = np.clip(((p - x) * e).sum(1) / np.maximum((e * e).sum(1), 1e-18), 0, 1); q = x + t[:, None] * e; d = np.linalg.norm(q - p, axis=1); m = d < best; best = np.where(m, d, best); Q = np.where(m[:, None], q, Q); B = np.zeros_like(bc); B[:, i], B[:, j] = 1 - t, t; bc = np.where(m[:, None], B, bc)
    return Q, bc
def patch(S, o, n, up, w, h, nu, nv, th, taper=1., lift=.0, shape=None, W=None, puff=0.):
    """a flat piece (pocket, flap, tab) of nu x nv fields laid on a surface with thickness th and walls down to it; o middle, n outwards, up its upper direction"""
    n = unit(n); up = unit(up - n * (up @ n)); r = np.cross(up, n); u, v = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(-1, 1, nv + 1)); k = 1 + (taper - 1) * (1 - v) / 2; x, y = u * k * w / 2, v * h / 2
    if shape is not None: x, y = shape(u, v, x, y)
    p = o + x[..., None] * r + y[..., None] * up; q = (p + n * .10).reshape(-1, 3); t = fast.cast(q, np.tile(-n, (len(q), 1)), S.m.X, S.m.F, far=False); t = np.where(np.isfinite(t), t, np.nanmedian(t[np.isfinite(t)])); t = np.minimum(t, np.median(t) + .045); b = q - n * t[:, None]; _, A, _ = S.at(b); N = A[:, :3]; pf = (puff * np.maximum((1 - u ** 2) * (1 - v ** 2), 0) ** .5).ravel(); top = b + N * (th + lift + pf)[:, None] if np.ndim(th) else b + N * (th + lift + pf[:, None]); m = nu + 1; F = []
    for j in range(nv):
        for i in range(nu): a, b_, c, d = j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i; F += [[a, b_, c], [a, c, d]]
    rim = [i for i in range(m)] + [j * m + nu for j in range(1, nv + 1)] + [nv * m + i for i in range(nu - 1, -1, -1)] + [j * m for j in range(nv - 1, 0, -1)]; lo = b[rim] - N[rim] * .003; g = len(top); k = len(rim); mid = top[rim].mean(0); NR = unit(top[rim] - mid)
    A = A.copy(); 
    if W is not None: A[:, 3:] = W
    AR = A[rim].copy(); AR[:, :3] = unit(NR + .2 * N[rim]); AT = A.copy(); AT[rim, :3] = unit(N[rim] + .6 * NR)
    F += [q for i in range(k) for j in [(i + 1) % k] for q in ([rim[j], rim[i], g + i], [rim[j], g + i, g + j])]
    M_ = Mesh(np.vstack([top, lo]), np.vstack([AT, AR]), F); nn = tri_normals(M_.X, M_.F); M_.F = M_.F[:, ::-1] if (nn[:g] * N).sum() < 0 else M_.F; return M_
