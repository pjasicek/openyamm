"""From the simulated single layer to a garment: cut out along a torn outline, given a thickness and a lining at the openings; detailed mesh and game mesh. garment.py vest <sim> | pants <sim>"""
import sys
from sdf import *
import body as B, cloth_in as CI
from nb import W, Part, normals, pad, tris, subdiv, edges, thin, lap, Tree
def clip(v, T, s):
    """triangles where s > 0; new points on the line s = 0"""
    s = np.where(np.abs(s) < 1e-7, 1e-7, s); g = s[T] > 0; n = g.sum(1); keep = [T[n == 3]]; E = {}; ex = []
    def pt(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: t = np.clip(s[k[0]] / (s[k[0]] - s[k[1]]), .04, .96); E[k] = len(v) + len(ex); ex.append(v[k[0]] * (1 - t) + v[k[1]] * t)
        return E[k]
    out = []
    for t, q in zip(T[(n == 1) | (n == 2)], g[(n == 1) | (n == 2)]):
        i = int(np.argmax(q)) if q.sum() == 1 else int(np.argmin(q)); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; p, r = pt(a, b), pt(a, c); out += [(a, p, r)] if q.sum() == 1 else [(p, b, c), (p, c, r)]
    v = np.vstack([v, np.array(ex).reshape(-1, v.shape[1])]); T = np.vstack(keep + [np.array(out, int).reshape(-1, 3)]); u, i = np.unique(T, return_inverse=True); return v[u], i.reshape(-1, 3)
def biggest(v, T):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n, c = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(len(v),) * 2), directed=False); k = np.bincount(c[T[:, 0]]).argmax(); T = T[c[T[:, 0]] == k]; u, i = np.unique(T, return_inverse=True); return v[u], i.reshape(-1, 3)
def border(T):
    e = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); k = np.sort(e, 1); u, i, c = np.unique(k, axis=0, return_inverse=True, return_counts=True); return e[c[i.ravel()] == 1]
def thicken(v, T, t, depth, m, soft=0., tuck=None):
    """outer layer as it is, inner layer t further in, only as deep as one can look into the openings; a rim joins them"""
    n = normals(v, T); b = border(T); bi = np.unique(b); d = cKDTree(v[bi]).query(v)[0]; depth = depth(v) if callable(depth) else depth; tt = t * np.ones(len(v)) * np.where(d < 1e-9, .8, 1.); inner = v - n * tt[:, None]; inner[bi] = inner[bi] if tuck is None else tuck(v[bi], inner[bi]); k = (d[T] < (depth[T] if np.ndim(depth) else depth)).any(1); Ti = T[k][:, ::-1] + len(v); rim = np.vstack([np.c_[b[:, 1], b[:, 0], b[:, 0] + len(v)], np.c_[b[:, 1], b[:, 0] + len(v), b[:, 1] + len(v)]]); F = np.vstack([T, Ti, rim]); M = np.array([m] * len(T) + [m + 'in'] * (len(Ti) + len(rim))); V = np.vstack([v, inner]); u, i = np.unique(F, return_inverse=True); return V[u], i.reshape(-1, 3), M
LID = dict(Vest=(1.045, -1, 'vestin'), Trousers=(.935, 1, 'pantsin'))
def lid(g, v, T, n, z, up, m):
    """a dark disc closes the garment inside: nobody looks through an open hem or waist when he lies down; the vest's one also from above, through the collar of the corpse"""
    c = v[np.abs(v[:, 2] - z) < .012].mean(0); c[2] = z; a = np.arange(n) / n * 2 * np.pi; d = np.c_[np.sin(a), np.cos(a), 0 * a]; h, i, _ = Tree(v, T).rays(np.repeat(c[None], n, 0), d, .6); ok_ = i >= 0; assert ok_.mean() > .6, 'lid'; h = np.interp(np.arange(n), np.flatnonzero(ok_), h[ok_], period=n)
    q = np.vstack([c + d * (h - .010)[:, None], c]); f = np.array([(k, (k + 1) % n, n) if up < 0 else ((k + 1) % n, k, n) for k in range(n)]); f = np.vstack([f, f[:, ::-1] + (0 if up > 0 else len(q))]) if up < 0 else f; q = np.vstack([q, q + [0, 0, .001]]) if up < 0 else q; n = len(f); return np.vstack([g[0], q]), np.vstack([g[1], f + len(g[0])]), np.r_[g[2], [m] * n]
def rag(a, seed, amp, n):
    """torn hem: height (0 .. amp) over the angle a. No two teeth alike: long rags, stretches where the hem is almost whole, single notches, points that lean to one side"""
    r = np.random.default_rng(seed); w = r.lognormal(0, .62, n); x = np.cumsum(w) / w.sum() * 2 * np.pi; X, K = [], []; lo = r.uniform(.10, .42, n); lo = .5 * lo + .5 * np.roll(lo, 1)
    for i in range(n):
        a0, a1 = (x[i - 1] if i else 0.), x[i]; u = a1 - a0; kind = r.choice(4, p=(.34, .30, .22, .14)); b = lo[i]
        if kind == 0: c = r.uniform(.25, .75); X += [a0, a0 + c * u]; K += [b + r.uniform(.10, .30), b * r.uniform(0, .5)]                                      # a rag that hangs, blunt or leaning
        elif kind == 1: X += [a0, a0 + .35 * u, a0 + .7 * u]; K += [b, b + r.uniform(-.05, .08), b + r.uniform(-.06, .06)]                                 # almost whole
        elif kind == 2: c = r.uniform(.35, .65); X += [a0, a0 + (c - .16) * u, a0 + c * u, a0 + (c + .10) * u]; K += [b, b, r.uniform(.70, 1.), b + .05]     # one deep notch
        else: X += [a0, a0 + .12 * u, a0 + .55 * u]; K += [r.uniform(.45, .65), b * .3, b * .15]                                                         # a broad long flap
    X, K = np.array(X), np.array(K); a = a % (2 * np.pi); return amp * np.interp(a, np.r_[X[-1] - 2 * np.pi, X, X[0] + 2 * np.pi], np.r_[K[-1], K, K[0]])
def make(name, sim, field, target, dens, t, depth, m, micro=None):
    d = np.load(W / f'{sim}.npz'); f = pad(d['f']); v = d['v'].astype(float); E = edges(f); v = lap(v, E, 1, .35); r = d['v0'].astype(float)
    if name == 'Trousers':                                  # below the knee the cloth hangs along the shin, it does not stand off like a bell
        q = B.sp(v); k = np.clip((B.K0[2] + .03 - q[:, 2]) / (B.K0[2] - B.A0[2]), 0, 1); ax = B.K0 + np.outer(k, B.A0 - B.K0); d_ = (q - ax) * [1, 1, 0]; l_ = np.linalg.norm(d_ / [.125, .092, 1], axis=1); far = 1.; w_ = ss(.54, .44, q[:, 2]); m_ = np.where(l_ > far, 1 - w_ * (1 - (far + (l_ - far) * .40) / np.maximum(l_, 1e-6)), 1.); q = ax * [1, 1, 0] + d_ * m_[:, None] + q * [0, 0, 1]; v = np.c_[np.where(v[:, 0] >= 0, 1, -1) * q[:, 0], -q[:, 1], q[:, 2]]
    if name == 'Trousers':                                  # nowhere inside the boots
        q = B.sp(v); ax = np.stack([np.interp(-q[:, 2], [-B.H0[2], -B.K0[2], -B.A0[2]], [B.H0[i], B.K0[i], B.A0[i]]) for i in (0, 1)], 1); k = 1 + ss(.012, .055, q[:, 0]) * np.interp(q[:, 2], [.24, .30, .38, .46, .54, .62, .70, .84], [0, .10, .15, .06, .02, -.05, -.08, 0]); r_ = (q[:, :2] - ax) * k[:, None] + ax; v[:, 0] = np.where(v[:, 0] >= 0, 1, -1) * r_[:, 0]; v[:, 1] = -r_[:, 1]      # closer about the thigh, wider about knee and shin: the sprite's breadth
        import boots as BO; ds = lambda x: BO.outer(B.sp(x)) - .0060 - .0040 * ss(.03, .012, np.abs(BO.front(B.sp(x)) * .05))
        for _ in range(6):
            i = np.nonzero(v[:, 2] < .40)[0]; dd = ds(v[i]); i = i[dd < 0]; dd = dd[dd < 0]
            if not len(i): break
            gr = np.stack([(ds(v[i] + e) - ds(v[i] - e)) for e in np.eye(3) * .002], 1); v[i] -= unit(gr) * dd[:, None] * 1.1
    if name == 'Trousers':
        for _ in range(3): vl = lap(v, E, 1, .6); k_ = (ss(.18, .24, v[:, 2]) * ss(.50, .42, v[:, 2]))[:, None]; v = v * (1 - k_) + vl * k_      # no step where the boot ends inside
    if name == 'Trousers':                                  # the hole for the tail closes round its root
        tl = lambda x: B.tail(B.sp(x), False); bp = v[np.unique(border(tris(f)[0]))]; bp = bp[(bp[:, 1] > .02) & (bp[:, 2] > .66) & (np.abs(bp[:, 0]) < .12) & (tl(bp) < .06)]; print('tail hole points', len(bp), 'gap mm', (tl(bp).max() * 1e3).round(1) if len(bp) else 0)
        w_ = np.exp(-(cKDTree(bp).query(v)[0] / .030) ** 2) * (np.abs(tl(v)) < .07)
        for _ in range(3): d0 = tl(v); gr = unit(np.stack([(tl(v + e) - tl(v - e)) for e in np.eye(3) * .002], 1)); v = v - gr * ((d0 + .002) * w_ * .8)[:, None]
        print('gap now mm', (tl(v[w_ > .98]).max() * 1e3).round(1))
    if name == 'Vest':                                      # long folds over the back, from the right shoulder down to the left hip
        for _ in range(3): vl = lap(v, E, 1, .6); k_ = np.exp(-((v[:, 2] - 1.27) / .035) ** 2)[:, None]; v = v * (1 - k_) + vl * k_
        n_ = normals(v, tris(f)[0]); a_ = np.arctan2(v[:, 2] - .93, -(v[:, 0] - .16)); r_ = np.hypot(v[:, 2] - .93, v[:, 0] - .16); bk = ss(-.02, .10, v[:, 1]) * ss(.10, .20, r_) * ss(.95, 1.03, v[:, 2]) * ss(1.485, 1.43, v[:, 2]); wv = np.sin(a_ * 21 + 1.6 * np.sin(r_ * 9) + .8); v = v + n_ * (.0075 * bk * (np.abs(wv) ** .8 * np.sign(wv) * (.65 + .35 * np.sin(r_ * 13 + a_ * 5))))[:, None]
    if name == 'Vest':                                      # the knot the cloth sim left beside the tail is drawn smooth
        k_ = np.exp(-(np.linalg.norm((v - [-.062, .232, .975]) / [.055, .06, .042], axis=1)) ** 4)[:, None]
        for _ in range(60): v = v + (lap(v, E, 1, .6) - v) * k_
    if name == 'Vest':                                      # nowhere inside him
        ds = lambda x: np.minimum(B.bare(x), 9.) - .0075
        for _ in range(8):
            dd = ds(v); i = np.nonzero(dd < 0)[0]
            if not len(i): break
            gr = np.stack([(ds(v[i] + e) - ds(v[i] - e)) for e in np.eye(3) * .002], 1); v[i] -= unit(gr) * dd[i][:, None] * 1.05
        print('vest inside', len(i), flush=True)
        vf = CI.vest_in(r * [1, -1, 1]); ed_ = clip(np.c_[v, r], tris(f)[0], vf); bp = ed_[0][np.unique(border(ed_[1]))][:, :3]; bp = bp[EDGE(bp)]; d_, i_ = cKDTree(bp).query(v); off = g_(bp); w_ = np.exp(-(d_ / .042) ** 2)      # collar, lapels and arm holes lie on the fur all the way round
        print('vest edge off the body mm before', np.percentile(off * 1e3, [50, 90, 100]).round(1))
        for _ in range(5): d0 = g_(v); v = v - grad(g_, v) * (np.maximum(d0 - .0070, 0) * w_ * .8)[:, None]
        print('vest edge now mm', np.percentile(g_(v[w_ > .97]) * 1e3, [50, 90, 100]).round(1), flush=True)
    vv, ff, _ = subdiv(np.c_[v, r], f, np.zeros(len(f)), None, 1); T, _ = tris(ff); D, DT = clip(vv, T, field(vv[:, 3:] * [1, -1, 1], vv[:, :3])); D, DT = biggest(D, DT); c = vv[:len(v)]; T, _ = tris(f); L, LT = clip(c, T, field(c[:, 3:] * [1, -1, 1], c[:, :3])); L, LT = biggest(L, LT)
    dv = D[:, :3]
    if micro: dv = dv + normals(dv, DT) * micro(D[:, 3:] * [1, -1, 1], dv)[:, None]
    ls = L[:, :3].copy(); eL = edges(np.c_[LT, np.full(len(LT), -1)]); bL = np.unique(border(LT)); in_ = ss(.004, .022, cKDTree(ls[bL]).query(ls)[0])[:, None]
    for _ in range(9 if name == 'Trousers' else 5): ls = ls + (lap(ls, eL, 1, .6) - ls) * in_          # the game mesh takes the cloth without its overlapping folds; those go into the normal map
    if name == 'Vest':                                      # the hollow between collar and shoulder without a fold
        x_ = np.abs(ls[:, 0]); k_ = in_ * (ss(1.31, 1.36, ls[:, 2]) * ss(.19, .15, x_) * ss(.05, .09, x_))[:, None]
        for _ in range(25): ls = ls + (lap(ls, eL, 1, .6) - ls) * k_
    u, lt, _ = thin(ls, LT, target, lambda p: dens(p * [1, -1, 1])); lv = ls[u]
    tk = tuck_vest if name == 'Vest' else None; a, b = thicken(dv, DT, t, depth, m, tuck=tk), thicken(lv, lt, t, depth, m, tuck=tk); P_ = lambda T: np.c_[T, np.full(len(T), -1)]
    a, b = lid(a, dv, DT, 48, *LID[name]), lid(b, lv, lt, 14, *LID[name])
    Part(name, a[0], P_(a[1]), a[2], b[0], P_(b[1]), b[2]).save(); print(f'{name}: detailed {len(a[1])}, game {len(b[1])} triangles ({len(lt)} outside)', flush=True)
EDGE = lambda b: (b[:, 2] > 1.10) & ~((b[:, 1] > .02) & (np.abs(b[:, 0]) < .125) & (b[:, 2] < 1.22))      # collar, opening in front and arm holes; not the hem, not the tears in the back
g_ = lambda x: np.minimum(B.bare(x), 9.)
def grad(f, x): return unit(np.stack([(f(x + e) - f(x - e)) for e in np.eye(3) * .002], 1))
def tuck_vest(b, inner):
    """the edge of collar and arm holes is turned in and ends inside the fur: no dark gap between cloth and neck"""
    k = EDGE(b)[:, None]; x = b.copy()
    for _ in range(3): x = x - grad(g_, x) * np.clip(g_(x) + .0160, 0, .030)[:, None]
    return np.where(k, x, inner)
def vest_field(q, now):
    a = np.arctan2(q[:, 0], q[:, 1] + .10); back = ss(1.2, 2.2, np.abs(a)); hem = CI.vest_in(q); r = q[:, 2] - np.interp(q[:, 1], [-.25, -.05, .05], [.925, .945, .985])      # hem alone
    tear = rag(a, 4, 1., 26) * (.024 + .058 * back) - .010; o = np.where(r < .10, np.minimum(np.where(hem >= r - 1e-6, 1., hem), r - tear), hem)
    return o - .0025 * np.sin(q[:, 1] * 190 + q[:, 0] * 120) * (r > .10)
def pants_field(q, now):
    x = q[:, 0]; s = np.sign(x); c = np.where(s > 0, 0, 0) + s * (B.K0[0] + (B.A0[0] - B.K0[0]) * .5); fy = -.02; a = np.arctan2(x - c, q[:, 1] - fy); lo = np.where(s > 0, rag(a, 21, .085, 15), rag(a, 33, .090, 17)) + np.where(s > 0, .235, .222); hole = B.tail(np.c_[np.abs(x), -now[:, 1], now[:, 2]], False) + .0035 + .002 * np.sin(8 * np.arctan2(x, q[:, 2] - .9)); return np.minimum(np.minimum(now[:, 2] - lo, q[:, 2] - .215), np.where(q[:, 1] < -.1, hole, 1.))
def weave(q, v): return 0 * q[:, 0]
if __name__ == '__main__':
    w, sim = sys.argv[1:3]
    if w == 'vest': make('Vest', sim, vest_field, 950, lambda q: .45 + .35 * ss(1.02, .96, q[:, 2]), .0055, lambda v: .034 + .075 * ss(1.09, 1.05, v[:, 2]) + .19 * ss(.10, .04, v[:, 1]) * ss(1.00, 1.05, v[:, 2]) * ss(1.36, 1.30, v[:, 2]) + .034 * ss(1.15, 1.25, v[:, 2]), 'vest')
    else: make('Trousers', sim, pants_field, 1100, lambda q: .45 + .3 * ss(.36, .28, q[:, 2]) + .2 * np.exp(-((q[:, 2] - .5) / .06) ** 2), .0055, lambda v: .034 + .060 * ss(.52, .47, v[:, 2]) + .070 * ss(.70, .78, v[:, 2]) * ss(0, .05, v[:, 1]) * ss(.12, .08, np.abs(v[:, 0])), 'pants')
