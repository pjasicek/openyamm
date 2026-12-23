"""Step 1b: everything she wears, as surfaces S(u,v) sampled twice from the same formulas: parts.py builds work/hi.npz (fine, with folds, piping, cords, strands) and work/lo.npz (the knots alone = LOD0 topology).
Dimensions are read off the body masters (1.72 mm per pixel of the 1024 px sheet, floor at 990). Skin, hands and shoes come from body.py / limbs.py."""
import sys
from geo import *
from scipy.interpolate import PchipInterpolator as PC
from scipy.spatial import cKDTree
COL = dict(dress=(.36, .20, .58), white=(.80, .77, .72), hair=(.80, .62, .30), skin=(.80, .57, .47), cord=(.25, .17, .12), brass=(.62, .48, .22), steel=(.33, .30, .28), shoe=(.36, .22, .14), pearl=(.86, .83, .86), leg=(.70, .66, .60))
E = .86; YC = -.045; R = np.random.default_rng(312)
def tab(t): t = np.array(sorted(t), float); return lambda z: PC(t[:, 0], t[:, 1:])(np.clip(z, t[0, 0], t[-1, 0]))
sp_ = lambda s: np.sign(s) * np.abs(s) ** E
def section(T, th, z, add=0.):
    q = T(z); s, c = np.sin(th), np.cos(th); x = q[..., 0] * sp_(s); y = YC + np.where(c > 0, -(YC - q[..., 1]), q[..., 2] - YC) * np.abs(c) ** E; p = np.stack([x, y, np.broadcast_to(z, x.shape)], -1)
    n = un(np.stack([s / np.maximum(q[..., 0], .01), -np.where(c > 0, c / (YC - q[..., 1]), c / (q[..., 2] - YC)), 0 * s], -1)); return p + n * np.asarray(add)[..., None] if np.ndim(add) else p + n * add
def theta(T, x, z): return np.sign(x) * np.arcsin(np.clip((np.abs(x) / T(z)[..., 0]) ** (1 / E), 0, 1))
def noise(*w, seed=0):
    """soft pseudo-random relief, -1..1"""
    r = np.random.default_rng(seed); o = 0
    for k in range(18): a = r.normal(size=len(w)); a = a / np.linalg.norm(a) * r.uniform(.5, 1.6); o = o + np.sin(sum(x * y for x, y in zip(a, w)) + r.uniform(0, 6.3)) / 5
    return o
def rev(f): return [[q[0]] + list(q[:0:-1]) for q in f]            # turned, on the same diagonals
def sub(k, n): k = np.asarray(k, float); return np.interp(np.linspace(0, len(k) - 1, (len(k) - 1) * n + 1), np.arange(len(k)), k)
def patch(S, us, vs, n=1, keep=None, close=False, nu=None, flip=False):
    """S(U,V) on the knots; n: subdivisions per cell; keep(i,j): coarse cells to build"""
    nu = nu or n; U, V = np.meshgrid(sub(us, nu), sub(vs, n), indexing='ij'); p = S(U, V); A, B = U.shape; v = p.reshape(-1, 3); f = []; A_ = A - 1 if close else A
    for i in range(A - 1):
        for j in range(B - 1):
            if keep and not keep(i // nu, j // n): continue
            a, b = i * B + j, ((i + 1) % A_) * B + j; q = [a, b, b + 1, a + 1]; f.append(q[::-1] if flip else q)
    return compact(v, f)
def weld(ps, eps=4e-4):
    v = np.vstack([p for p, _ in ps]); f = []; o = 0
    for p, g in ps: f += [[i + o for i in q] for q in g]; o += len(p)
    t = cKDTree(v).query_pairs(eps, output_type='ndarray'); m = np.arange(len(v))
    for a, b in sorted(map(tuple, np.sort(t, 1))): m[b] = min(m[b], m[a])
    while (m[m] != m).any(): m = m[m]
    f = [list(dict.fromkeys(int(m[i]) for i in q)) for q in f]; return compact(v, [q for q in f if len(q) > 2])
def face_out(v, f, c):
    """turns a sheet so that it faces away from the points c"""
    v = np.asarray(v); q = tri(f); m = v[q].mean(1); n = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]]); return f if (n * (m - c)).sum() > 0 else rev(f)
# ---------- the form under the bodice
TB = tab([(.84, .222, -.243, .145), (.94, .195, -.236, .128), (.99, .187, -.234, .122), (1.06, .186, -.236, .118), (1.12, .191, -.232, .122), (1.165, .195, -.214, .124), (1.21, .195, -.190, .124), (1.26, .191, -.158, .122), (1.295, .180, -.122, .114), (1.32, .158, -.082, .100), (1.332, .125, -.050, .085)])
TS = tab([(.965, .190, -.232, .124), (.94, .204, -.240, .134), (.90, .224, -.247, .150), (.82, .249, -.257, .180), (.65, .280, -.272, .212), (.40, .324, -.292, .248), (.20, .364, -.312, .282), (.075, .392, -.325, .305)]); HEM = .075; NF = 13
def bust(p):
    x, z = np.abs(p[..., 0]), p[..., 2]; w = np.where(z < 1.115, .058, .092); a = np.exp(-(np.abs(x - .090) / .076) ** 2.6 - (np.abs(z - 1.115) / w) ** 2.4) * ss(-.09, -.16, p[..., 1]); q = p.copy(); q[..., 1] -= .064 * a; q[..., 0] += np.sign(p[..., 0]) * .012 * a * (x > .09); return q
def waist(th, z, add):
    a, b = section(TB, th, z, add), section(TS, th, z, add); r = lambda p: np.hypot(p[..., 0], p[..., 1] - YC); return np.where((r(a) > r(b))[..., None], a, b)
def torso(th, z, add=0.): return bust(section(TB, th, z, add))
_t = np.linspace(0, 2 * math.pi, 181)[:-1]; _z = np.r_[np.linspace(.90, 1.30, 81), np.linspace(1.302, 1.332, 14)]; hv, hf = grid(np.array([torso(_t, np.full(180, z)) for z in _z]), cap1=True); hf = outward(hv, hf); HT = Tree(hv, hf); O = np.array([0, -.03, 1.165])
def over(x, ph, add=0.):
    """the yoke: across x, angle ph from the front (0) over the shoulder (pi/2) to the back (pi)"""
    x, ph = np.broadcast_arrays(np.asarray(x, float), np.asarray(ph, float)); o = np.stack([x, np.full(x.shape, O[1]), np.full(x.shape, O[2])], -1); d = np.stack([0 * x, -np.cos(ph), np.sin(ph)], -1); t = HT.ray(o.reshape(-1, 3) + [2.3e-4, 1.1e-4, 1.7e-4], d.reshape(-1, 3))[0].reshape(x.shape); p = o + d * np.nan_to_num(t, nan=.05)[..., None]
    if np.any(add): p = p + HT.near(p.reshape(-1, 3))[4].reshape(p.shape) * np.asarray(add)[..., None]
    return p
def phi(x, z, back=False):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); o = np.stack([x, np.full(x.shape, .6 if back else -.6), z], -1); s = -1. if back else 1.; t = HT.ray(o.reshape(-1, 3) + [2.3e-4, 0, 1.7e-4], [0, s, 0])[0].reshape(x.shape); y = o[..., 1] + s * t; return np.arctan2(z - O[2], -(y - O[1]))
XN, XA = .096, .158                                             # half width of the neckline, of the bodice at the armholes
nz = lambda x: 1.182 - .010 * np.exp(-(x / .018) ** 2) + .004 * (np.abs(x) / XN) ** 6     # neckline front with the small notch
bz = lambda x: 1.284 + .026 * (np.abs(x) / XN) ** 2                                        # and behind
def rows(x):
    c = np.clip(x, -XN, XN); a = phi(c, nz(c)); b = phi(c, bz(c), True); return a, b
def armx(u, ph):
    """the armhole is cut in a curve: wider at its foot, in front and behind"""
    k = np.maximum(ss(.62, 0, ph), ss(math.pi - .62, math.pi, ph)); a = np.abs(u); return np.sign(u) * np.where(a > XN, XN + (a - XN) * (1 + .32 * k), a)
def yoke(u, v, add=0.):
    a, b = rows(u); k = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8.]); q = np.stack([0 * a, a, .66 * a + .34 * math.pi / 2, .30 * a + .70 * math.pi / 2, 0 * a + math.pi / 2, .5 * (b + math.pi / 2), b, .5 * (b + math.pi), 0 * a + math.pi], -1); i = np.clip(v.astype(int), 0, 7); t = v - i
    ph = np.take_along_axis(q, i[..., None], -1)[..., 0] * (1 - t) + np.take_along_axis(q, i[..., None] + 1, -1)[..., 0] * t; return over(armx(u, ph), ph, np.zeros(u.shape) + add)
def rise(p, o): return p + HT.near(p.reshape(-1, 3))[4].reshape(p.shape) * np.asarray(o)[..., None]
def low_edge(th):
    """lower edge of the bodice: two points in front, rising to the waist"""
    a = np.abs((th + math.pi) % (2 * math.pi) - math.pi); x = np.interp(a, [0, .10, .24, .62, 1.0, 1.6, math.pi], [.866, .862, .846, .915, .945, .955, .962]); return x
ZT = O[2]; xs = np.array([-XA, -.128, -XN, -.048, 0, .048, XN, .128, XA]); thf = theta(TB, armx(xs, 0 * xs), np.full(9, ZT)); thb = math.pi - thf[::-1]
def wr(p, th, z):                                             # bodice wrinkles: pulled across the waist, away from the lacing
    f = ss(.93, .99, z) * ss(1.12, 1.03, z); return .0016 * f * np.sin(z * 190 + 9 * noise(th * 2.2, z * 11, seed=77)) * (.6 + .4 * noise(th * 3, z * 20, seed=78)) * ss(.12, .5, np.abs(np.sin(th))) + .0012 * noise(th * 9, z * 40, seed=5)
def bodice0(n):
    hi = n > 1; T = np.r_[thf, np.linspace(thf[-1], thb[0], 7)[1:-1], thb, 2 * math.pi + thf[0] - (thf[0] + 0) * 0]; side = np.linspace(thb[-1], 2 * math.pi + thf[0], 7)[1:-1]; T = np.r_[thf, np.linspace(thf[-1], thb[0], 5)[1:-1], thb, np.linspace(thb[-1], 2 * math.pi + thf[0], 5)[1:]]
    xk = np.interp(np.linspace(0, 8, 129), np.arange(9), xs); tk = np.interp(np.linspace(0, 8, 129), np.arange(9), thf); tb = np.interp(np.linspace(0, 8, 129), np.arange(9), thb); off = np.full(129, .007)
    top = lambda t: rise(torso(t, np.full(len(t), ZT)), np.full(len(t), .007)); da = np.vstack([yoke(xk, 0 * xk, .007) - top(tk), yoke(xk[::-1], 0 * xk + 8, .007) - top(tb)]); ta = np.r_[tk, tb]
    def fix(th, v): return np.stack([np.interp(th, np.r_[ta, ta[0] + 2 * math.pi], np.r_[da[:, i], da[0, i]]) for i in range(3)], -1) * ss(.55, 1, v)[..., None]
    def ring(th, v): return ring0(th, v) + fix(th, v)
    def ring0(th, v): lo = low_edge(th); z = lo + (ZT - lo) * v; o = .007 + .0125 * ss(.050, .012, z - lo); o = o + (wr(None, th, z) if hi else 0) * ss(1, .9, v); k = ss(.965, 1.0, z)[..., None]; return waist(th, z, o) * (1 - k) + rise(torso(th, z), o) * k
    vs = [0, .16, .34, .50, .62, .72, .82, .91, 1.0]; a = patch(ring, T, vs, n); y = patch(lambda u, v: yoke(u, v, .007), xs, np.arange(9.), n, keep=lambda i, j: not (2 <= i <= 5 and 1 <= j <= 5)); v, f = weld([a, y], 2.5e-3 / (1 if not hi else 3)); f = face_out(v, f, np.array([0, YC, 1.05])); e0 = ring(sub(T, n), 0 * sub(T, n)); e1 = waist(sub(T, n), low_edge(sub(T, n)) + .004, .008)
    h, hf_ = grid(np.array([e0, e1])[:, :-1]); hf_ = face_out(h, hf_, np.array([0, YC, 1.2])); return weld([(v, f), (h, hf_)], 1e-5)
SH, EL, WR_ = np.array([.190, -.020, 1.258]), np.array([.272, .012, 1.086]), np.array([.345, -.006, .925]); RB = .0875; RA = RB + .0002      # the top puff is a ball about the shoulder joint; the armhole lies just outside it
def ring_at(s, a, add=.007):
    """the armhole: where the form under the bodice is RA away from the shoulder joint; a runs round the arm (0 front, pi/2 up, pi back, 3pi/2 down)"""
    a = np.asarray(a, float); lo, hi_ = np.full(a.shape, math.radians(35)), np.full(a.shape, math.radians(150)); c = SH * [s, 1, 1]
    def pt(g): return c + RA * np.stack([s * np.cos(g), -np.sin(g) * np.cos(a), np.sin(g) * np.sin(a)], -1)
    g = np.linspace(math.radians(35), math.radians(165), 131); q = np.array([HT.signed(pt(np.full(a.shape, x)).reshape(-1, 3)).reshape(a.shape) - add for x in g]); o = np.empty(a.shape)
    for i in np.ndindex(a.shape): k = np.where((q[:-1][(slice(None),) + i] > 0) & (q[1:][(slice(None),) + i] <= 0))[0]; k = k[0] if len(k) else int(np.abs(q[(slice(None),) + i]).argmin()); d0, d1 = q[(k,) + i], q[(min(k + 1, 130),) + i]; o[i] = g[k] + (g[1] - g[0]) * (d0 / (d0 - d1) if d0 != d1 else 0)
    return pt(o)
def border(v, f, s):
    """the armhole's border loop of a mesh, starting at its lowest front corner, over the shoulder to the back"""
    E = {}
    for q in f:
        q = list(q); q = [a for i, a in enumerate(q) if a != q[i - 1]]
        for a, b in zip(q, q[1:] + q[:1]): E[(a, b)] = 1
    nx = {a: b for a, b in E if (b, a) not in E}; best = None
    while nx:
        a = next(iter(nx)); L = [a]
        while L[-1] in nx: L.append(nx.pop(L[-1]))
        if v[L].mean(0)[0] * s > .1 and L[0] == L[-1]: best = L[:-1] if best is None or len(L) > len(best) else best
    return np.array(best)
HP = {}                                                     # which knots of the hem the bodice's border shares
def bodice(n):
    """the bodice with round armholes: the border is laid on the ring, the cloth about it follows smoothly and stays on the form"""
    v, f = bodice0(n); f = [list(q) for q in f]; ed = edges(f)
    for s in (1, -1):
        L = border(v, f, s); c = SH * [s, 1, 1]; an = np.unwrap(np.arctan2(v[L, 2] - c[2], -(v[L, 1] - c[1]))); an = an if an[-1] > an[0] else an
        # even spacing round the ring, turned so that the sum of the shifts is least; the fine mesh keeps the same knots
        K = L[::n] if n > 1 else L; m = len(L) // n; sg = np.sign(an[-1] - an[0]); base = np.arange(len(L)) / len(L) * 2 * math.pi * sg; off = np.angle(np.exp(1j * (an - base)).mean()); q_ = round(off / (math.pi / 12)); off = q_ * math.pi / 12; HP[s] = q_ % 2; tgt = ring_at(s, base + off); d = np.zeros_like(v); d[L] = tgt - v[L]
        w = v - c; dist = np.linalg.norm(w, axis=1); free = (dist < .19) & (v[:, 0] * s > .0965); free[L] = 0; dl = cKDTree(v[L]).query(v)[0]; fall = ss(.075, .0, dl)
        near = cKDTree(v[L]).query(v[free], k=min(4 * n, len(L))); wt = 1 / (near[0] + 1e-4) ** 2; wt /= wt.sum(1)[:, None]; d[free] = (d[L][near[1]] * wt[..., None]).sum(1) * fall[free][:, None]; p = v + d; q = np.where(free)[0]; sd, _, qq, _, nn = HT.near(v[q]); h = ((v[q] - qq) * nn).sum(1); _, _, q2, _, n2 = HT.near(p[q]); p[q] = q2 + n2 * np.clip(h, .006, .02)[:, None]
        # nothing of the cloth inside the ring
        w = p[q] - c; r = np.linalg.norm(w, axis=1); lim = RA + .004; bad = r < lim; p[q[bad]] = c + w[bad] / r[bad][:, None] * lim; v = p
    return v, f
def neck_loop(n, add=.007, inset=0.):
    """the neckline as a closed curve: front left to right, up her left strap, behind, down"""
    k = 12 * n; x = np.linspace(-XN, XN, k) ; a, b = rows(np.array([XN])); a, b = a[0], b[0]; st = np.linspace(a, b, k + 2)[1:-1]; g = 1 - inset / XN
    P = np.vstack([over(x * g, phi(x * g, nz(x) + inset * 0) , add * np.ones(k)), over(np.full(k, XN - inset), st, add * np.ones(k)), over(x[::-1] * g, phi(x[::-1] * g, bz(x[::-1]) + inset * 0, True), add * np.ones(k)), over(np.full(k, -XN + inset), st[::-1], add * np.ones(k))]); return P
def arm_loop(s, n, add=.006, under=0.): return ring_at(s, np.linspace(0, 2 * math.pi, 24 * n, endpoint=False), add)
def resample(c, n, closed=True):
    c = np.asarray(c); q = np.vstack([c, c[:1]]) if closed else c; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, d[-1], n + 1 if closed else n); o = np.c_[[np.interp(t, d, q[:, i]) for i in range(3)]].T; return o[:-1] if closed else o
SKIN = [None]; BOD = [None]
def frill(n):
    """chemise frill: even small waves, out from under the neckline, its foot on the skin and its lip clear of it"""
    FR0 = -.0015 if n == 1 else -.003; W = 21; k = 4 if n == 1 else 16; sh = .5 if n == 1 else 0.; N = W * k; c = resample(neck_loop(4, .001), N * 4); d_, _, _, _, nn = HT.near(c); t = un(np.roll(c, -1, 0) - np.roll(c, 1, 0)); cc_ = np.array([0, -.03, 1.27]); d = un(np.cross(nn, t)); d = np.where(((cc_ - c) * d).sum(1)[:, None] < 0, -d, d); back = ss(-.055, .075, c[:, 1]); d = un(d + nn * (.25 + .1 * back)[:, None] + np.outer(back, [0, 0, 1.4]))
    for _ in range(int(N * 4 * .10)): d = un(d + .5 * np.roll(d, 1, 0) + .5 * np.roll(d, -1, 0)); nn = un(nn + .5 * np.roll(nn, 1, 0) + .5 * np.roll(nn, -1, 0))
    # even spacing at the lip, not at the root, so the waves keep their width round the corners
    lip = c + d * .030; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([lip * .5 + c * .5, (lip * .5 + c * .5)[:1]]), axis=0), axis=1))]; i = np.interp((np.arange(N) + sh) / N * L[-1], L, np.arange(N * 4 + 1)); pick = lambda q: (lambda j, u: q[j % (4 * N)] * (1 - u)[:, None] + q[(j + 1) % (4 * N)] * u[:, None])(np.floor(i).astype(int), i - np.floor(i)); c, d, nn = pick(c), un(pick(d)), un(pick(nn)); back = ss(-.055, .075, c[:, 1])
    wv = np.cos((np.arange(N) + sh) / k * 2 * math.pi); wv = np.sign(wv) * np.abs(wv) ** .8; ws = [(-.45, 0), (.08, .12), (1, 1)] if n == 1 else [(q, max(q, 0) ** .9) for q in np.linspace(-.45, 1, 16)]; w = .032 - .004 * back; row = []
    # clearance of the whole column from the skin, smoothed along the neck: no steps
    raw = np.array([c + d * (w * q)[:, None] + nn * (-.003 + .0065 * float(ss(-.45, .15, q))) for q, _ in ws]); lift = np.zeros((N, 3)); G_ = lambda x, it: x if it == 0 else G_(.5 * x + .25 * np.roll(x, 1, 0) + .25 * np.roll(x, -1, 0), it - 1)
    for _ in range(10):
        p = (raw[1:] + lift[None]).reshape(-1, 3); dd, _, qq, _, ns = SKIN[0].near(p, .08); h = np.where(((p - qq) * ns).sum(1) < 0, -dd, dd).reshape(-1, N); need = np.maximum(.0070 - h, 0); j = need.argmax(0); nd = need[j, np.arange(N)]; dr = ns.reshape(-1, N, 3)[j, np.arange(N)]
        if nd.max() < .0006: break
        lift = lift + G_(dr * nd[:, None], 3 * k) * 1.25
    for q, kk in ws: row.append(c + d * (w * (q + (.05 if n > 1 else .085) * kk * wv))[:, None] + lift * float(ss(.05, .6, q)) + nn * (FR0 + (.0035 - FR0) * float(ss(-.45, .15, q)) + (.0046 if n == 1 else .0052) * kk * wv + (.0008 * kk * np.sin(np.arange(N) / k * 2 * math.pi * 3) if n > 1 else 0))[:, None])
    if n == 1:                                                                                # the foot on the real low bodice, buried; the second row just inside its edge
        BT = Tree(*BOD[0]); z = BT.near(row[0]); row[0] = z[2] - un(z[4]) * .003; z = BT.near(row[1]); row[1] = z[2] - un(z[4]) * .0016 + d * .0012
        for _ in range(60):                                                                   # the lip runs on round the corners, no column crosses the next
            tt = un(np.roll(row[1], -2, 0) - np.roll(row[1], 1, 0)); g = ((np.roll(row[2], -1, 0) - row[2]) * tt).sum(1); bad = np.where(g < .0022)[0]
            if not len(bad): break
            for j in bad: q = (j + 1) % N; m = (.0026 - g[j]) / 2; row[2][j] -= tt[j] * m; row[2][q] += tt[j] * m
        print('lip crossings left', len(bad))
    row = np.array(row); t = un(np.roll(c, -1, 0) - np.roll(c, 1, 0)); sn_ = un(np.cross(t, un(row[-1] - row[0]))); sn_ *= np.sign(np.median((sn_ * nn).sum(1))); inn = (row[2:] if n == 1 else row[5:][::-1]) - sn_ * .0026; _, _, q0, _, sn0 = SKIN[0].near(row[0] if n > 1 else row[1] * .5 + row[2] * .5, .08); inn = np.concatenate([inn, [q0 - sn0 * .007]]); v, f = grid(np.concatenate([row, inn])); K = tri(f[:N * (len(row) - 1)]); q = np.cross(v[K[:, 1]] - v[K[:, 0]], v[K[:, 2]] - v[K[:, 0]]); fl = (q * nn[K[:, 0] % N]).sum(1); print('frill lift mm', (np.linalg.norm(lift, axis=1).max() * 1000).round(1), 'turned', (fl * np.sign(fl.sum()) < 0).sum()); return v, f if fl.sum() > 0 else rev(f)
# ---------- skirt, apron, waist
def warp(th): return th + .10 * np.sin(2 * th + .6) + .07 * np.sin(5 * th + 2)
def fold(th, z, hi=False):
    a = .0040 + .0290 * ss(.94, .16, z) ** .85; w = warp(th); fr = ss(.9, .35, np.abs((th + math.pi) % (2 * math.pi) - math.pi)) * ss(.36, .46, z); big = 1 + .30 * np.cos(2 * w + .7) + .22 * np.cos(3 * w + 2.2); x_ = np.cos(NF * w); o = a * big * (1 - .62 * fr) * (np.sign(x_) * np.abs(x_) ** .85 + .22 * np.cos(NF * w * 2 + 1) * hi)
    if hi: o = o + .0028 * ss(.70, .92, z) * ss(.965, .93, z) * np.cos(46 * th) + .0022 * noise(th * 6, z * 7, seed=9) + .0010 * noise(th * 20, z * 22, seed=4)
    return o
hemw = lambda th: HEM + .004 * np.cos(5 * th + 1) - .009 * np.cos(NF * warp(th)) * (1 + .30 * np.cos(2 * warp(th) + .7))
def skirt(n):
    hi = n > 1; t = np.linspace(0, 2 * math.pi, 40); 
    for _ in range(40): t = t - (warp(t) - warp(np.array([0.]))[0] - np.linspace(0, 2 * math.pi, 40)) * .6
    vs = np.array([0, .035, .10, .20, .33, .48, .64, .80, .93, 1.])
    def S(th, v): z = .962 + (hemw(th) - .962) * v; return section(TS, th, z, fold(th, z, hi))
    v, f = patch(S, t, vs, n, close=True); f = face_out(v, f, np.array([0, YC, .5])); tt = t[:-1]; h = S(tt, 1 + 0 * tt); ins = section(TS, tt, hemw(tt) + .012, fold(tt, .1) - .010); up = section(TS, tt, np.full(39, .42), -.055 * np.ones(39)); mid = section(TS, tt, np.full(39, .20), fold(tt, .1) * .5 - .034); lv, lf = grid(np.array([h, ins, mid, up]), cap1=True); lf = [q[::-1] for q in face_out(lv, lf, np.array([0, YC, .25]))]; return weld([(v, f), (lv, lf)], 1e-6) if n == 1 else (v, f)
AX = tab([(.90, .118, 0), (.70, .182, 0), (.41, .262, 0)]); AH = .405
def apron_z(u, v): return .925 + (AH + .007 * np.sin(u * 7.5 + .8) - .925) * v
def apron_th(u, z): return theta(TS, u * AX(z)[..., 0], z)
def apron_o(u, v, z, hi): return .0035 + .017 * ss(0, .6, v) * (1 + .55 * np.cos(u * 8.3 + .7 * v + 1.2) + .18 * np.cos(u * 15 + 2)) + (.0016 * noise(u * 9, v * 8, seed=21) + .0010 * noise(u * 26, v * 22, seed=2) if hi else 0)
def apron(n):
    """lies on the skirt's folds: a soft maximum of its own waves and of the folds below"""
    def lay(u, v, z): a = apron_o(u, v, z, n > 1); b = np.max([fold(apron_th(u + e, z), z, False) for e in (-.05, 0, .05)], axis=0) + .010 * ss(0, .25, v) + .009 * ss(.45, .85, v); k = ss(.02, .20, v); return a * (1 - k) + k * .004 * np.logaddexp(a / .004, b / .004)
    hi = n > 1; hem = lambda u, v, z: (lambda e: lay(u, v, z) * (1 - e) + (np.maximum(fold(apron_th(u, z), z, False), 0) + .0075 + .004 * ss(.5, .9, v)) * e)(ss(.72, 1, np.abs(u))); us = np.linspace(-1, 1, 17); vs = [0, .10, .24, .40, .56, .72, .87, 1.]
    def S(u, v): z = apron_z(u, v); return section(TS, apron_th(u, z), z, hem(u, v, z))
    v, f = patch(S, us, vs, n); f = face_out(v, f, np.array([0, YC, .6])); ps = [(v, f)]; k = 1 if n == 1 else n
    s = sub(us, k); q = sub(vs, k); rim = np.vstack([S(np.full(len(q), -1.), q), S(s, np.ones(len(s)))[1:], S(np.full(len(q), 1.), q[::-1])[1:]]); c = np.array([0, YC, .7]); zi = np.minimum(rim[:, 2] + .010, .93); ti = theta(TS, rim[:, 0], zi); sv_, sf_ = skirt(n); inn = section(TS, ti, zi, .05); dd = un(np.c_[-inn[:, 0], YC - inn[:, 1], 0 * zi]); tt_ = Tree(sv_, sf_).ray(inn, dd)[0]; inn = inn + dd * (np.nan_to_num(tt_, nan=.05) + .004)[:, None]; w, g = grid(np.array([rim, inn]), close_u=False); g = face_out(w, g, np.array([0, -.29, .65])); ps.append((w, g)); return weld(ps, 1e-6)
def band(n):
    t = np.linspace(0, 2 * math.pi, 25)
    def S(th, v): b = low_edge(th); z = np.minimum(b + .020, .975) - .058 * v; return waist(th, z, .0085 + .0035 * np.sin(math.pi * v) - .004 * ss(.8, 1, v) + ((.0016 * np.sin(v * 19 + 3 * np.sin(2 * th)) + .0008 * noise(th * 12, v * 5, seed=8)) if n > 1 else 0))
    v, f = patch(S, t, [0, .5, 1], n, close=True); return v, face_out(v, f, np.array([0, YC, .94]))
def on_apron(x, z, add): th = theta(TS, x, z); u = x / AX(z)[..., 0]; v = (.925 - z) / (.925 - AH); return section(TS, th, z, apron_o(u, v, z, False) + add)
PX = (.045, .185); PZ_ = (.832, .668)
def pocket(n):
    def S(u, v):
        r = .16; x = PX[0] + (PX[1] - PX[0]) * (u * (1 - .07 * v) + .035 * v); z = PZ_[0] + (PZ_[1] - PZ_[0]) * v; cor = ss(.82, 1, v) * np.abs(2 * u - 1) ** 6; x = x - np.sign(u - .5) * .016 * cor; z = z + .010 * cor; bul = np.sin(np.clip(u, 0, 1) * math.pi) ** .6 * (1 - ss(.55, 1, v)) ; return on_apron(x, z, .0035 + .019 * bul)
    us, vs = [0, .1, .36, .64, .9, 1], [0, .18, .5, .85, 1]; v, f = patch(S, us, vs, n); c = np.array([.11, YC, .75]); f = face_out(v, f, c); k = n; a, b = sub(us, k), sub(vs, k); rim = np.vstack([S(np.zeros(len(b)), b), S(a, np.ones(len(a)))[1:], S(np.ones(len(b)), b[::-1])[1:], S(a[::-1], np.zeros(len(a)))[1:-1]]); inn = np.array([on_apron(np.array([p[0]]), np.array([p[2]]), -.001)[0] for p in rim]); w, g = grid(np.array([rim, inn])); g = face_out(w, g, np.array([.115, -.28, .75])); top = [(v, f), (w, g)]; return weld(top, 1e-6)
def bow(n):
    """knot, two loops and two tails behind"""
    hi = n > 1; ps = []; b0 = section(TB, np.array([math.pi]), np.array([.935]), .012)[0]; K = b0 + [0, .020, .004]
    a = np.linspace(0, 2 * math.pi, 9); kn = lambda u, v: K + np.stack([.026 * np.cos(u) * np.sin(v) ** .7, .020 * np.cos(v) * 1.0, .031 * np.sin(u) * np.sin(v) ** .7], -1) * (1 + (.07 if hi else 0) * np.cos(u * 6 + v * 3))[..., None]; ps.append((patch(kn, a, np.linspace(.004, math.pi / 2 + .4, 4), n, close=True), K))
    for s in (1, -1):                                          # a loop: a flattened bag that leaves the knot, widens and droops
        L = lambda t: K + np.stack([s * (.012 + .128 * np.sin(t * 1.45)), .004 + .022 * np.sin(t * math.pi), -.012 * t - .100 * t ** 2.2], -1)
        def S(u, v):
            t = np.clip(v, 0, 1); c = L(t); w = .018 + .040 * np.sin(np.clip(t, 0, 1) * math.pi * .82) ** 1.1; w = w * np.sqrt(np.clip(1 - .8 * ss(.72, 1, t) ** 2, 0, 1)); d = .010 + .017 * np.sin(t * math.pi * .9); al = 1.15 * t; ax = np.stack([s * np.sin(al) * .9, 0 * t, np.cos(al)], -1); g = 1 + (.10 * np.cos(u * 5 + 2) * (1 - t) + .05 * np.sin(u * 9 + t * 7) if hi else 0); return c + ax * (w * np.cos(u) * g)[..., None] + np.stack([0 * t, d * np.sin(u) * g, 0 * t], -1)
        us = np.linspace(0, 2 * math.pi, 11); vs = [0, .16, .36, .58, .78, .92, 1.0]; v, f = patch(S, us, vs, n, close=True); m = (len(vs) - 1) * n; A = (len(us) - 1) * n; c = len(v); v = np.vstack([v, v[[i * (m + 1) + m for i in range(A)]].mean(0) + [s * .004, 0, -.004]]); f = f + [[i * (m + 1) + m, ((i + 1) % A) * (m + 1) + m, c] for i in range(A)]; ps.append(((v, outward(v, f)), None))
    for s, ln, sw in ((1, .40, .10), (-1, .30, -.075)):        # tails: her left one longer
        def C(t): z = K[2] - .02 - ln * t; q = TS(z); return np.stack([sw * t * (1 - .15 * t) + s * .004, q[..., 2] + .034 + .012 * np.sin(t * 5 + s), z], -1)
        def S(u, v):
            c = C(v); w = .014 + .034 * ss(0, .75, v); cut = .042 * ss(.8, 1, v) * (u * s); wav = .010 * ss(.05, .6, v) * np.sin(u * 2.6 + v * 5 + s) + (.0028 * np.sin(u * 7 + 3 * v) * ss(0, .3, v) + .0012 * noise(u * 9, v * 30, seed=3) if hi else 0); return c + np.stack([u * w, wav, -cut], -1)
        us = np.linspace(-1, 1, 5); vs = [0, .14, .32, .52, .72, .88, 1.]; v, f = patch(S, us, vs, n); f = face_out(v, f, np.array([0, -.5, .7])); w = v - np.array([0, .0032, 0]); g = rev(f); A, B = (len(us) - 1) * n + 1, (len(vs) - 1) * n + 1; o_ = len(v); q = [i * B for i in range(A)][::-1]; q = list(range(0, B)) + [i * B + B - 1 for i in range(1, A)] + [(A - 1) * B + j for j in range(B - 2, -1, -1)]; h = [[a, b, b + o_, a + o_] for a, b in zip(q[:-1], q[1:])]; vv = np.vstack([v, w]); h = h if (np.cross(vv[h[0][1]] - vv[h[0][0]], vv[h[0][3]] - vv[h[0][0]]) @ (vv[h[0][0]] - v.mean(0))) > 0 else rev(h); ps.append(((vv, list(f) + [[i + o_ for i in x] for x in g] + h), None))
    return weld([(v, f if c is None else face_out(v, f, c)) for (v, f), c in ps], 1e-7)
# ---------- sleeves
def arm_path(s):
    """point on the arm at the length s from the shoulder; a soft elbow"""
    L1 = np.linalg.norm(EL - SH); d1, d2 = un(EL - SH), un(WR_ - EL); s = np.asarray(s, float); w = .03; x = s - L1; k = np.where(x < -w, 0, np.where(x > w, x, (x + w) ** 2 / (4 * w))); return SH + d1 * (s - k)[..., None] + d2 * k[..., None]
ARM = np.linalg.norm(EL - SH) + np.linalg.norm(WR_ - EL); J = [-.030, .104, .236, ARM - .010]; RAD = [.086, .083, .076]; NK = [.074, .055, .050, .039]; STRIPE = 8
D1 = un(EL - SH); E1 = un(np.array([0, -1., 0]) - D1 * (D1 @ np.array([0, -1., 0]))); E2 = np.cross(D1, E1)
_g = math.atan2(NK[1], J[1]); BALL = PC([_g, _g + .10, _g + .24, 1.02, 1.30, 1.65, math.pi], [math.hypot(NK[1], J[1]), .1195, .1130, .0985, .0895, RB, RB])      # reach of the top puff over the angle from the arm: a ball, drawn out to the first groove
def turned(a, b): v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
PIN = np.array([1., -.12, -.10]); PIN /= np.linalg.norm(PIN); TT0 = turned(D1, PIN)
def sleeve(s, n, bands=False):
    """three puffs; the first is a ball about the shoulder joint and closes inside the body, so the armhole stays filled whichever way the arm turns"""
    hi = n > 1; A = 16; ang = np.linspace(0, 2 * math.pi, A + 1); vs = [0, .18, .36, .53, .70, .87, 1, 1.12, 1.32, 1.5, 1.68, 1.88, 2, 2.12, 2.32, 2.5, 2.68, 2.88, 3]
    def ring_dir(u, g): return np.cos(g)[..., None] * D1 + np.sin(g)[..., None] * (np.cos(u)[..., None] * E1 + np.sin(u)[..., None] * E2)
    _w = np.cross(D1, PIN); _full = math.asin(np.linalg.norm(_w)) if D1 @ PIN > 0 else math.pi - math.asin(np.linalg.norm(_w)); _w = un(_w)
    def ball_dir(u, t):                                      # one ring that opens from the groove and turns towards the armhole
        d = ring_dir(u, _g + (math.radians(142) - _g) * (1 - t)); x = _full * ss(0, 1, 1 - t); c, q = np.cos(x)[..., None], np.sin(x)[..., None]; return d * c + np.cross(_w, d) * q + _w * (d @ _w)[..., None] * (1 - c)
    def stripe(u, top):                                      # distance from the nearest band's middle over the half pitch; on the top puff the bands crowd to its outer side
        U_ = np.where(top, u + .12 * np.sin(u + math.pi / 2), u); N_ = np.where(top, 12, STRIPE); return np.abs(((U_ + math.pi / N_) % (2 * math.pi / N_)) - math.pi / N_) * N_ / math.pi
    def relief(u, w_, top=False):                                       # gathers at the grooves, soft folds between, raised bands
        st = stripe(u, top); return .0030 * (1 - w_) * np.cos(24 * u) + .0024 * w_ * np.cos(STRIPE * u + math.pi) + .0012 * noise(u * 4, w_ * 5, seed=30 + (s > 0)) + .0024 * ss(.40, .33, st)
    def S(u, v):
        i = np.clip(v.astype(int), 0, 2); t = np.clip(v - i, 0, 1); a, b = np.array(J)[i], np.array(J)[i + 1]; sl = a + (b - a) * t; r0, r1 = np.array(NK)[i], np.array(NK)[i + 1]; R_ = np.array(RAD)[i]; w = np.sin(math.pi * t) ** .52; r = r0 + (r1 - r0) * t; r = r + (R_ - r) * w + .0005; r = r + (relief(u, w) if hi else 0)
        c = arm_path(sl); fr = ss(-.06, .30, sl)[..., None]; ax = un(D1 * (1 - fr) + un(WR_ - EL) * fr); up = np.array([0, -1., 0]); f1 = un(up - ax * (ax @ up)[..., None]); f2 = np.cross(ax, f1); p = c + (f1 * np.cos(u)[..., None] + f2 * np.sin(u)[..., None]) * r[..., None]
        t0 = np.clip(v, 0, 1); d = ball_dir(u, t0); g = np.arccos(np.clip(d @ D1, -1, 1)); w0 = ss(1.0, .80, t0); rr = BALL(g) + (relief(u, w0, True) * ss(0, .1, t0) if hi else .0018 * w0); q = SH + d * rr[..., None]; return np.where(v[..., None] < 1, q, p)
    v, f = patch(S, ang, vs, n, nu=n, close=True); m = len(vs) * 0 + (len(vs) - 1) * n + 1; k = [i * m for i in range((len(ang) - 1) * n)]; c = len(v); v = np.vstack([v, v[k].mean(0)]); f = [list(q) for q in f] + [[k[i], k[(i + 1) % len(k)], c] for i in range(len(k))]
    # orientation from the lower puffs, then the bands as their own part of the fine mesh
    U = np.repeat(sub(ang, n)[:-1], m); w_ = v * [s, 1, 1]; o = f[:-len(k)]; cen = arm_path(np.array([J[1] + .05]))[0]; h = [q for q in o if (q[0] % m) >= 8 * n]; tq = tri(h); fl = (np.cross(v[tq[:, 1]] - v[tq[:, 0]], v[tq[:, 2]] - v[tq[:, 0]]) * (v[tq].mean(1) - cen)).sum() > 0; last = f[-len(k):]; e = (o[0][0], o[0][1]); f = o if fl else rev(o); E = {(a, b) for q in f for a, b in zip(q, q[1:] + q[:1])}; last = last if (last[0][1], last[0][0]) in E else rev(last); f = f + last; f = f if s > 0 else rev(f)
    if hi and bands is not None:
        st = lambda q: (lambda w: stripe(np.angle(np.exp(1j * U[w]).mean()), min(x % m for x in w) < 6 * n) < .36)([x for x in q if x < len(U)]); k_ = np.array([st(q) for q in f]); g = [q for q, z in zip(f, k_) if z == bands]; return compact(w_, g)
    return w_, f
def sleeve_cords(s):
    """purple cords in the two grooves and at the cuff"""
    o = []
    for a, r in ((J[1], NK[1]), (J[2], NK[2]), (J[3] - .002, NK[3] + .002)):
        u = np.linspace(0, 2 * math.pi, 160, endpoint=False); fr = float(ss(-.06, .30, a)); ax = un(D1 * (1 - fr) + un(WR_ - EL) * fr); up = np.array([0, -1., 0]); f1 = un(up - ax * (ax @ up)); f2 = np.cross(ax, f1); c = arm_path(np.array([a]))[0]; o.append(tube(c + (np.cos(u)[:, None] * f1 + np.sin(u)[:, None] * f2) * (r + .003), .0036, 8, up=ax, closed=True))
    v, f = weld(o, 1e-9); return v * [s, 1, 1], f if s > 0 else rev(f)
def join(q):
    v = np.vstack([a for a, _ in q]); f = []; o = 0
    for a, b in q: f += [[i + o for i in x] for x in b]; o += len(a)
    return v, f
def hem(s, n):
    """the armhole's bound edge: a round lip on the bodice, turned in against the ball"""
    N = 24 * n; a = np.linspace(0, 2 * math.pi, N, endpoint=False); e = ring_at(s, a, .0072); c = SH * [s, 1, 1]; r = un(e - c); nn = HT.near(e)[4]; nn = un(nn); t = un(np.roll(e, -1, 0) - np.roll(e, 1, 0)); o = un(np.cross(t, nn)); o = o * np.sign((o * (e - e.mean(0))).sum(1).mean())
    b0 = e.copy()
    if n == 1: k = np.arange(N) % 2 != HP[s]; b0[k] = (np.roll(e, 1, 0)[k] + np.roll(e, -1, 0)[k]) / 2          # between the shared knots the bodice is a straight edge
    on = lambda q, h: q
    if n == 1: BT = Tree(*BOD[0]); on = lambda q, h: (lambda z: z[2] + un(z[4]) * h)(BT.near(q))
    rows = [on(b0 + o * .0074, -.0050), on(e + o * .0046, .0032), e - o * .0006 + nn * .0016, e - o * .0004 - nn * .014] if n == 1 else [b0 + o * (.0095 if n == 1 else .0105) - nn * (.0012 if n == 1 else .0004), e + o * .0040 + nn * .0036, e - o * .0006 + nn * .0016, e - o * .0004 - nn * .014]; g, f = grid(np.array(rows)); k = tri(f); q = np.cross(g[k[:, 1]] - g[k[:, 0]], g[k[:, 2]] - g[k[:, 0]]); m = k[:, 0] < N; return g, f if (q[m] * nn[k[m, 0]]).sum() > 0 else rev(f)
def cuff(s, n):
    N = 24 * (8 if n > 1 else 1); a = np.arange(N) / N * 2 * math.pi; ax = un(WR_ - EL); up = np.array([0, -1., 0]); f1 = un(up - ax * (ax @ up)); f2 = np.cross(ax, f1); row = []
    for q, r, k in ([(-.020, .043, 0), (.004, .049, .5), (.030, .061, 1), (.028, .058, 1), (.0, .042, 0), (-.014, .014, 0)] if n == 1 else [(-.02 + .05 * t, .043 + .018 * t ** .8, t ** .8) for t in np.linspace(0, 1, 12)]): w = np.cos(a * 12) + (.15 * np.sin(a * 36) if n > 1 else 0); c = WR_ + ax * (q - .010); row.append(c + (np.cos(a)[:, None] * f1 + np.sin(a)[:, None] * f2) * (r + .0048 * k * w)[:, None] + ax * (.0016 * k * np.cos(a * 12))[:, None])
    v, f = grid(np.array(row)); v = v * [s, 1, 1]; return v, face_out(v, f, WR_ * [s, 1, 1]) if n > 1 else outward(v, f)
# ---------- cords, eyelets, piping
def lacing(n, back):
    hi = n > 1; z = np.linspace(1.150, .882, 7) if not back else np.linspace(1.262, .985, 9); w = .034 if not back else .029; f = lambda x, zz, a: (section(TB, theta(TB, x, zz) if not back else math.pi - theta(TB, x, zz), zz, a) if back else bust(section(TB, theta(TB, x, zz), zz, a))); out, eye = [], []
    for i in range(len(z) - 1):
        for s in (1, -1):
            t = np.linspace(0, 1, 13 if hi else 3); x = s * w * (2 * t - 1); zz = z[i] + (z[i + 1] - z[i]) * t; c = f(x, zz, (.0105 if hi else .0088) + .0022 * np.sin(math.pi * t) * (1 if s > 0 else -.2)); o = np.array([0, YC, zz.mean()])
            if hi: v, g = tube(c, .0036, 8, up=(0, 1, 0)); out.append((v, g))
            else: tt = un(np.gradient(c, axis=0)); nn = un(c - o); b = np.cross(tt, nn); r = np.array([c - b * .0045 - nn * .004, c + nn * .0036, c + b * .0045 - nn * .004]); v, g = grid(r, close_u=False); out.append((v, face_out(v, g, o)))
    if hi:
        for zz in z:
            for s in (1, -1): c0 = f(np.array([s * w]), np.array([zz]), .0085)[0]; nn = un(c0 - [0, YC, zz]); e1 = un(np.cross(nn, [0, 0, 1])); e2 = np.cross(nn, e1); a = np.linspace(0, 2 * math.pi, 16, endpoint=False); eye.append(tube(c0 + (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2) * .0058, .0019, 8, up=nn, closed=True))
    v = weld(out, 1e-8); return v, (weld(eye, 1e-8) if hi else None)
def piping(n):
    ps = [tube(resample(neck_loop(6, .0095, -.002), 400), .0030, 8, up=(1, .2, .1), closed=True), tube(resample(neck_loop(6, .0085, -.011), 400), .0018, 8, up=(1, .2, .1), closed=True)]
    for s in (1, -1): l = arm_loop(s, 12, .009); ps.append(tube(resample(l, 240), .0034, 8, up=(s, .1, .1), closed=True)); m = l.mean(0); 
    th = np.linspace(0, 2 * math.pi, 400, endpoint=False); ps.append(tube(waist(th, low_edge(th), .0195 + 0 * th), .0026, 8, up=(0, 0, 1), closed=True)); return weld(ps, 1e-9)
def seam_front():
    z = np.linspace(.875, 1.180, 160); return tube(bust(section(TB, 0 * z, z, .0062)), .0016, 6, up=(0, 1, 0))
# ---------- scissors: at the origin, blades down -z, loops up; then put into the pocket
def scissors(n):
    hi = n > 1; ps = []
    for s in (1, -1):
        a = np.linspace(0, 2 * math.pi, 41 if hi else 10)[:-1]; c = np.array([s * .027, 0, .098]); el = np.stack([.0205 * np.cos(a) , 0 * a, .029 * np.sin(a)], -1); r = math.radians(-16 * s); el = np.stack([el[:, 0] * math.cos(r) + el[:, 2] * math.sin(r), el[:, 1], -el[:, 0] * math.sin(r) + el[:, 2] * math.cos(r)], -1); ps.append(tube(c + el, .0052, 12 if hi else 4, up=(0, 1, 0), closed=True))
        sh = spline([[s * .019, .0, .070], [s * .012, 0, .045], [s * .004, .001 * s, .018], [-s * .003, .002 * s, -.004]], 24 if hi else 4); ps.append(tube(sh, np.linspace(.0062, .0075, len(sh)), 12 if hi else 4, up=(0, 1, 0)))
        m = 24 if hi else 4; z = np.linspace(.004, -.138, m); w = np.interp(z, [-.138, -.10, -.02, .004], [.0010, .0065, .0105, .0095]); x0 = -s * .0015; row = np.array([[[x0 - w[i], .0018 * s, z[i]], [x0, .0018 * s + .0030 * (1 if s > 0 else -1), z[i]], [x0 + w[i], .0018 * s, z[i]], [x0, .0018 * s - .0004 * (1 if s > 0 else -1), z[i]]] for i in range(m)]); v, f = grid(row, cap0=True, cap1=True); ps.append((v, outward(v, f)))
    a = np.linspace(0, 2 * math.pi, 9 if not hi else 25)[:-1]; v, f = grid(np.array([np.stack([.0055 * np.cos(a), np.full(len(a), y), .0055 * np.sin(a)], -1) for y in (-.0075, .0075)]), cap0=True, cap1=True); ps.append((v, outward(v, f))); return weld(ps, 1e-9)
def sheath():
    """rest transform of the scissors: upright behind the pocket, leaning outward along the apron"""
    top = on_apron(np.array([.142]), np.array([.945]), .043)[0]; low = on_apron(np.array([.122]), np.array([.745]), .007)[0]; z = un(top - low); x = un(np.cross([0, 1, 0], z)); x = -x if x[0] < 0 else x; y = np.cross(z, x); return np.c_[x, y, z], low + z * .138
if __name__ == '__main__':
    sk = Mesh.load(P / 'work/skin2.npz'); v, f, _ = sk.p['Skin']; SKIN[0] = Tree(v, f); Q, o = sheath()
    for tag, n in (('lo', 1), ('hi', 8))[:1 if 'lo' in sys.argv else 2]:
        M = Mesh(); add = lambda name, vf, c: M.add(name, vf[0], vf[1], COL[c]); BOD[0] = bodice(n); add('Bodice', BOD[0], 'dress'); add('Frill', frill(n), 'white'); add('Skirt', skirt(n), 'dress'); add('Apron', apron(n), 'white'); add('Band', band(n), 'white'); add('Pocket', pocket(n), 'white'); add('Bow', bow(n), 'white')
        for s, S_ in ((1, 'L'), (-1, 'R')): add('Sleeve.' + S_, sleeve(s, n), 'white'); add('Cuff.' + S_, cuff(s, n), 'white'); add('Gusset.' + S_, hem(s, n), 'dress')
        if n > 1:
            for s, S_ in ((1, 'L'), (-1, 'R')): add('Stripes.' + S_, sleeve(s, n, True), 'dress'); add('Cords.' + S_, sleeve_cords(s), 'dress')
        for b in ((False, True) if n > 1 else (False,)):                                           # the lacing behind is flat enough for the bake
            c, e = lacing(n, b); add('Lace.' + 'FB'[b], c, 'cord')
            if e: add('Eyelets.' + 'FB'[b], e, 'brass')
        sv, sf = scissors(n); add('Scissors', (sv @ Q.T + o, sf), 'steel')
        if n > 1: add('Piping', piping(n), 'dress'); add('Seam', seam_front(), 'cord')
        M.save(P / f'work/{tag}_cloth.npz'); print(tag, {k: len(tri(x[1])) for k, x in M.p.items()}, sum(len(tri(x[1])) for x in M.p.values()))
