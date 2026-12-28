"""Step 4: everything he wears. Each piece is described once and built twice: hi (for the bake) and lo (the game mesh). Out: work/gear_hi.npz, work/gear_lo.npz, work/gear_at.npz
(per lo vertex: anchor on the body xyz, cloth place u, v), work/chains.json (cloth joints)."""
import sys
from limb import *
from scipy.spatial import Delaunay, cKDTree
q_ = np.load(P / 'work/skin_mid.npz'); SV, SF = q_['v'], tri(q_['f']); T = Tree(SV, SF); r_ = np.load(P / 'work/body_rig.npz'); J = dict(zip(map(str, r_['bn']), r_['J'])); PI = math.pi
hd = Mesh.load(P / 'work/head.npz', ['Head']); HT = Tree(*[hd.p['Head'][0], tri(hd.p['Head'][1])]); HI_ = np.load(P / 'work/head_info.npz'); PIV = HI_['pivot']
GOLD, RED, CLOTH, LINE, HAIR, BAND = (.80, .60, .26), (.62, .10, .09), (.42, .56, .22), (.36, .07, .07), (.74, .76, .70), (.62, .63, .53)
OUT = {'hi': Mesh(), 'lo': Mesh()}; AT = {}; CH = {}
def wavy(p, n, amp, seed, sc):
    r = np.random.default_rng(seed); o = 0; p = np.asarray(p, float)
    for _ in range(n): o = o + np.sin(p @ (r.normal(size=p.shape[-1]) * sc) + r.uniform(0, 6.28))
    return o * amp / math.sqrt(n)
class Part:
    def __init__(s, name, col): s.n, s.c = name, col; s.q = {'hi': [[], [], 0], 'lo': [[], [], 0]}; s.at = []
    def add(s, k, v, f, at=None):
        q = s.q[k]; q[0].append(np.asarray(v, float)); q[1] += [[int(i) + q[2] for i in p] for p in f]; q[2] += len(v)
        if k == 'lo': s.at.append(np.broadcast_to(np.asarray(at, float), (len(v), 5)) if at is not None else np.c_[v, np.zeros((len(v), 2))])
    def done(s):
        for k, (V, F, n) in s.q.items():
            if n: OUT[k].add(s.n, np.vstack(V), F, s.c)
        AT[s.n] = np.vstack(s.at)
# ------------------------------------------------------------------ cloth: a sheet S(u, v) cut out by loops in the (u, v) plane, with a lining behind it
def dense(L, step, asp, fray=0., seed=0):
    """a loop with points every `step` (u scaled by asp); fray: small ragged offsets"""
    L = np.asarray(L, float); o = []
    for a, b in zip(L, np.roll(L, -1, 0)): n = max(1, int(np.ceil(np.linalg.norm((b - a) * asp) / step))); o.append(a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None])
    o = np.vstack(o)
    if fray: r = np.random.default_rng(seed); t = np.roll(o, -1, 0) - np.roll(o, 1, 0); nn = np.c_[t[:, 1] * asp[1], -t[:, 0] * asp[0]]; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; a = r.normal(size=len(o)); a = np.convolve(np.r_[a[-2:], a, a[:2]], [.1, .25, .3, .25, .1], 'valid') + .6 * r.normal(size=len(o)); o = o + nn * (a * fray)[:, None] / asp
    return o
def cloth(part, S, loops, asp, period=None, lo=.05, hi=.0042, th=.006, seed=1, fray=.0022, names=None, back=None, uvat=None, extra=()):
    """loops[0]: the outline (with period: loops[0] upper and loops[1] lower edge, both running once round), the rest are holes. S(u, v) -> point, outward normal"""
    asp = np.asarray(asp, float); ring = period is not None; nb = 2 if ring else 1
    def inside(q, Ls):
        if ring: U = q[:, 0] % period; f = lambda L: np.interp(U, np.r_[L[-1, 0] - period, L[:, 0], L[0, 0] + period], np.r_[L[-1, 1], L[:, 1], L[0, 1]]); ok = (q[:, 1] > f(Ls[0])) & (q[:, 1] < f(Ls[1]))
        else: ok = Poly(Ls[0]).has(q)
        for h in Ls[nb:]:
            for d in ((0, period, -period) if ring else (0,)): ok &= ~Poly(h + [d, 0]).has(q)
        return ok
    def near(q, Ls):
        d = np.full(len(q), 9.)
        for L in Ls:
            for o in ((0, period, -period) if ring else (0,)):
                a = (L + [o, 0]) * asp; b = np.roll(a, -1, 0); 
                if ring and L is Ls[0] or ring and len(Ls) > 1 and L is Ls[1]: b[-1] = a[0] + np.array([period, 0]) * asp
                Q = q * asp
                for i in range(0, len(Q), 4000): x = Q[i:i + 4000, None]; ab = b - a; t = np.clip(((x - a) * ab).sum(2) / ((ab ** 2).sum(1) + 1e-12), 0, 1); d[i:i + 4000] = np.minimum(d[i:i + 4000], np.linalg.norm(x - a - t[..., None] * ab, axis=2).min(1))
        return d
    lo_loops = [np.asarray(L, float) for L in loops]
    # game mesh: outline points as given, inner points on a loose grid, Delaunay in the plane
    B = np.vstack(lo_loops); u0, u1 = (0, period) if ring else (B[:, 0].min(), B[:, 0].max()); v0, v1 = B[:, 1].min(), B[:, 1].max(); nu, nv = max(1, round((u1 - u0) * asp[0] / lo)), max(1, round((v1 - v0) * asp[1] / lo)); G = np.array([(u0 + (u1 - u0) * (i + (.5 if j % 2 else 0)) / nu, v0 + (v1 - v0) * (j + .5) / nv) for j in range(nv) for i in range(nu + (0 if ring else 1))]); EE = np.asarray(extra, float).reshape(-1, 2)
    if len(EE): dd = np.min([np.linalg.norm((G[:, None] - EE[None] - [o, 0]) * asp, axis=2).min(1) for o in ((0, period, -period) if ring else (0,))], 0); G = np.vstack([G[dd > lo * .62], EE]); G = G[inside(G, lo_loops)]; G = G[near(G, lo_loops) > (lo * .25 if ring else .010 if len(extra) else lo * .42)]; pts = np.vstack([B, G]); n = len(pts)
    A_ = np.vstack([pts + [o, 0] for o in ((0, period, -period) if ring else (0,))]); D_ = Delaunay(A_ * asp).simplices; c = A_[D_].mean(1); e1, e2 = A_[D_[:, 1]] - A_[D_[:, 0]], A_[D_[:, 2]] - A_[D_[:, 0]]; ar = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; D_ = np.where((ar > 0)[:, None], D_, D_[:, ::-1]); ok = inside(c, lo_loops) & (np.abs(ar) > 1e-9)
    if ring: ok &= (c[:, 0] >= 0) & (c[:, 0] < period)
    F = D_[ok] % n; bad = (F[:, 0] == F[:, 1]) | (F[:, 1] == F[:, 2]) | (F[:, 0] == F[:, 2]); F = F[~bad]
    p, nn = S(pts[:, 0], pts[:, 1]); tn = np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]); F = F if (tn * nn[F].mean(1)).sum() > 0 else F[:, ::-1]; e = border(F); rim = []
    for L in e: rim += [[L[i], L[i] + n, L[(i + 1) % len(L)] + n, L[(i + 1) % len(L)]] for i in range(len(L))]
    at = np.c_[p, pts] if uvat is None else np.c_[uvat(pts), pts]; part.add('lo', np.vstack([p + nn * th / 2, p - nn * th / 2]), F.tolist() + (F[:, ::-1] + n).tolist() + rim, np.vstack([at, at]))
    # detailed sheet: a fine grid, cut along the frayed loops
    hl = [dense(L if not ring or i > 1 else np.vstack([L, [L[0, 0] + period, L[0, 1]]]), .004, asp, fray, seed + i) for i, L in enumerate(lo_loops)]
    if ring: hl = [L[:-1] if 0 else L for L in hl]
    if ring:
        for i in (0, 1): L = lo_loops[i]; q = np.vstack([L, [L[0, 0] + period, L[0, 1]]]); o = []; 
        hl[0], hl[1] = [frayed(lo_loops[i], period, asp, fray, seed + i) for i in (0, 1)]
    nu, nv = int((u1 - u0) * asp[0] / hi), int((v1 - v0 + .1 / asp[1]) * asp[1] / hi); gu = np.linspace(u0, u1, nu + (0 if ring else 1), endpoint=not ring); gv = np.linspace(v0 - .02 / asp[1], v1 + .02 / asp[1], nv + 1); U, V = np.meshgrid(gu, gv, indexing='ij'); uv = np.c_[U.ravel(), V.ravel()]; I = np.arange(len(uv)).reshape(U.shape); I = np.vstack([I, I[:1]]) if ring else I; f = np.vstack([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])
    s = np.where(inside(uv, hl), 1, -1) * near(uv, hl); ph, nh = S(uv[:, 0], uv[:, 1], True); vv, ff, nh2, uvh = clip(ph, f, s, nh, uv); nh2 = un(nh2); tn = np.cross(vv[ff[:, 1]] - vv[ff[:, 0]], vv[ff[:, 2]] - vv[ff[:, 0]]); ff = ff if (tn * nh2[ff].mean(1)).sum() > 0 else ff[:, ::-1]; m = len(vv); e = border(ff); rim = []
    for L in e: rim += [[L[i], L[i] + m, L[(i + 1) % len(L)] + m, L[(i + 1) % len(L)]] for i in range(len(L))]
    part.add('hi', np.vstack([vv + nh2 * th / 2, vv - nh2 * th / 2]), ff.tolist() + (ff[:, ::-1] + m).tolist() + rim); return pts, F
def frayed(L, period, asp, fray, seed):
    r = np.random.default_rng(seed); u = np.arange(0, period, .0035 / asp[0]); v = np.interp(u, np.r_[L[-1, 0] - period, L[:, 0], L[0, 0] + period], np.r_[L[-1, 1], L[:, 1], L[0, 1]]); a = r.normal(size=len(u)); a = np.convolve(np.r_[a[-2:], a, a[:2]], [.1, .25, .3, .25, .1], 'valid') + .7 * r.normal(size=len(u)); return np.c_[u, v + a * fray / asp[1]]
# ---- mantle: from a stand-off collar over the shoulders to a torn hem. u: degrees from his front to his left, v: 0 collar lip .. 1 hem
KEY = {0: [(0, -.142, 1.662), (0, -.153, 1.640), (0, -.164, 1.612), (0, -.176, 1.586), (0, -.184, 1.560)], 38: [(.092, -.122, 1.742), (.110, -.136, 1.718), (.158, -.164, 1.668), (.214, -.190, 1.616), (.250, -.204, 1.552)], 68: [(.134, -.060, 1.796), (.154, -.070, 1.774), (.252, -.102, 1.752), (.366, -.138, 1.716), (.440, -.158, 1.640)],
       95: [(.142, .004, 1.810), (.162, .004, 1.788), (.262, .000, 1.772), (.386, -.002, 1.752), (.482, -.004, 1.690)], 125: [(.118, .068, 1.810), (.138, .082, 1.786), (.224, .112, 1.764), (.326, .150, 1.736), (.402, .176, 1.670)], 155: [(.060, .106, 1.810), (.070, .122, 1.786), (.118, .160, 1.742), (.168, .194, 1.698), (.200, .212, 1.640)], 180: [(0, .114, 1.808), (0, .131, 1.782), (0, .160, 1.736), (0, .184, 1.692), (0, .198, 1.638)]}
ka = sorted(KEY); rowsK = np.array([KEY[a] for a in ka]); ang = np.r_[ka, [360 - a for a in ka[-2:0:-1]]].astype(float); rowsK = np.vstack([rowsK, rowsK[-2:0:-1] * [-1, 1, 1]])
from scipy.interpolate import CubicSpline
KS = CubicSpline(np.r_[ang, 360.], np.concatenate([rowsK, rowsK[:1]]), bc_type='periodic'); VK = np.array([0, .09, .36, .70, 1.])
FOLDS = [(-34, 9, .036, 10, .12), (-3, 7, .018, -5, .25), (29, 9, .034, -9, .10), (60, 9, .040, 5, .10), (88, 8, .034, -4, .22), (116, 9, .042, 6, .10), (150, 9, .032, -6, .18), (186, 8, .022, 6, .30), (214, 9, .036, -7, .12), (244, 9, .040, -5, .10), (273, 8, .032, 5, .24), (301, 9, .042, -4, .10)]         # degrees, half width, depth (m), drift, from
RIM = [(3.1, .016, .4), (7.3, .011, 2.1), (11.7, .007, 4.4)]      # waves of the free edge: per turn, height (m), phase
SMALL = [(-18, 6, .012, 5, .30), (13, 5, .010, -4, .35), (45, 6, .012, 6, .30), (74, 5, .011, -3, .35), (101, 5, .013, 4, .30), (133, 6, .012, -5, .30), (168, 5, .011, 4, .35), (200, 6, .012, -4, .30), (229, 5, .013, 4, .35), (259, 6, .011, -4, .30), (287, 5, .012, 4, .30), (318, 6, .012, -4, .30)]
def creases(n, seed):
    """small falling folds between the big ones, bake only: angle, drift, bow, from, to, half width (deg), height (m)"""
    r = np.random.default_rng(seed); return [(i * 360 / n + r.uniform(-4, 4), r.uniform(-9, 9), r.uniform(-3, 3), *((r.uniform(.04, .12), r.uniform(.45, .8)) if i % 3 == 0 else (r.uniform(.22, .45), r.uniform(.95, 1.3))), r.uniform(1.3, 2.6), r.uniform(.0035, .0070)) for i in range(n)]
CREASE = creases(46, 604)
def mantle0(u, v, fine=False):
    u, v = np.asarray(u, float), np.asarray(v, float); K = KS(u % 360); ve = np.clip(v, -.15, 1.35); out = np.zeros((len(u), 3)); C = CubicSpline(VK, np.moveaxis(K, 1, 0), bc_type='natural')
    M_ = np.stack([np.interp(ve, VK, np.arange(5))]).T; i = np.clip(np.searchsorted(VK, ve, 'right') - 1, 0, 3); co = C.c[:, i, np.arange(len(u))]; dx = ve - VK[i]; out = co[0] * dx[:, None] ** 3 + co[1] * dx[:, None] ** 2 + co[2] * dx[:, None] + co[3]; return out
def mantle(u, v, fine=False):
    u, v = np.asarray(u, float), np.asarray(v, float); e = 1e-2; p = mantle0(u, v); du = mantle0(u + .5, v) - mantle0(u - .5, v); dv = mantle0(u, v + e) - mantle0(u, v - e); n = un(np.cross(dv, du)); n = n * np.sign((n * (p - [0, 0, 1.55])).sum(1))[:, None]; g = ss(.10, .85, v); h = np.zeros(len(u))
    for a, w, d, dr, v0_ in FOLDS + (SMALL if fine else []): x = (u - a - dr * v + 180) % 360 - 180; ww = w * (.75 + .35 * v); g_ = ss(v0_, min(v0_ + .6, 1.), v); d = d * 1.45; h += d * np.exp(-(x / ww) ** 2) * g_ - .50 * d * np.exp(-((x - 1.7 * ww) / ww) ** 2) * g_
    h += sum(z * np.sin(np.radians(k * u) + f0) for k, z, f0 in [(round(k), z, f0) for k, z, f0 in RIM]) * ss(.45, 1.1, v) + .006 * ss(.13, .05, v)                                           # the collar rolls outward
    if fine:
        c = np.radians(u); q = np.c_[np.cos(c), np.sin(c), v * .9]; h = h + wavy(q, 9, .0011, 5, 9.) + wavy(q * [1, 1, .35], 8, .0008, 6, 26.) + .0012 * np.exp(-((v - .05) / .03) ** 2)
        for x0, v0, x1, v1, w, hh in ((62, .22, 40, .60, .05, .004), (84, .25, 112, .55, .05, .004), (110, .18, 140, .42, .045, .0035), (238, .20, 215, .5, .05, .004), (276, .24, 300, .62, .05, .004), (300, .15, 322, .4, .045, .003), (18, .3, -12, .55, .05, .003), (170, .35, 196, .6, .05, .003)):
            t = np.linspace(0, 1, 24); cu, cv = x0 + (x1 - x0) * t, v0 + (v1 - v0) * t + .05 * np.sin(PI * t); d = np.sqrt((((u[:, None] - cu + 180) % 360 - 180) / 95) ** 2 + (v[:, None] - cv) ** 2); i = d.argmin(1); h = h + hh * np.sin(PI * np.clip(t[i], .02, .98)) * np.exp(-(d[np.arange(len(u)), i] / w) ** 2)
    if fine:
        for a, dr, bw, va, vb, w, hh in CREASE:
            t = (v - va) / (vb - va); x = (u - a - dr * t - bw * np.sin(PI * np.clip(t, 0, 1)) + 180) % 360 - 180; ww = w * (.7 + .6 * np.clip(t, 0, 1)); en = ss(-.02, .30, t) * ss(1.05, .60, t); h = h + hh * en * (np.exp(-np.abs(x / ww) ** 1.4) - .55 * np.exp(-((x - 1.9 * ww) / (1.2 * ww)) ** 2))
    p = p + n * h[:, None]; d, _, q, _, m = T.near(p, .3); sg = ((p - q) * m).sum(1); ua = np.abs((u + 180) % 360 - 180); gap = .012 + .016 * np.exp(-((ua - 45) / 22) ** 2 - ((v - .38) / .17) ** 2); lift = np.maximum(gap - np.where(sg < 0, -d, d), 0) * (d < .12); p = p + m * lift[:, None]; d, _, q, _, m = HT.near(p, .3); sg = ((p - q) * m).sum(1); lift = np.maximum(.010 - np.where(sg < 0, -d, d), 0) * (d < .08); return p + un(m * [1, 1, 0]) * lift[:, None], n
rm = np.random.default_rng(66); HEM = []; a = 0.
while a < 352:                                                  # rags of every width and length, blunt or slanting, a notch of its own depth between two of them
    w = min(float(np.clip(rm.lognormal(2.45, .50), 5, 26)), 356 - a); lv = 1.0 + .05 * math.sin(math.radians(2 * a + 40)) + rm.uniform(-.07, .08); sl = rm.uniform(-.06, .06)
    HEM += [(a, lv - sl)] + ([(a + w * rm.uniform(.35, .6), lv + rm.uniform(-.03, .05))] if w > 13 else []) + [(a + w * .82, lv + sl), (a + w * .92, lv - (rm.uniform(.14, .34) if rm.random() < .32 else rm.uniform(.03, .10)))]; a += w
HEM = np.array(sorted(HEM)); COL = np.array([(a, .020 * math.sin(math.radians(5 * a)) + rm.uniform(-.016, .016)) for a in np.arange(0, 360, 15.)])
def hole(u, v, ru, rv, n, seed): r = np.random.default_rng(seed); return np.array([(u + ru * math.cos(t) * r.uniform(.7, 1.2), v + rv * math.sin(t) * r.uniform(.7, 1.2)) for t in np.linspace(0, 2 * PI, n, endpoint=False)])
def tear(u, up, L, W, ang, n, seed):
    """a torn hole: L by W metres, slanted, uneven, its nearest edge `up` metres above the hem (review of STOP B, point 2)"""
    r = np.random.default_rng(seed); t = np.linspace(0, 2 * PI, n, endpoint=False) + r.uniform(-.28, .28, n); k = r.uniform(.62, 1.2, n); k[r.integers(n)] = 1.45; a = math.radians(ang); x, y = L / 2 * np.cos(t) * k, W / 2 * np.sin(t) * r.permutation(k); q = np.c_[x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)] / [.0052, .30]
    du = np.abs((HEM[:, 0] - u + 180) % 360 - 180); hem = min(HEM[du < 6, 1].min() if (du < 6).any() else 9., float(np.interp(u, HEM[:, 0], HEM[:, 1]))); q[:, 1] += hem - up / .30 - q[:, 1].max(); q[:, 0] += u; return q
HOL = [tear(31, .016, .046, .017, 24, 8, 3), tear(47, .040, .015, .010, -30, 5, 9), tear(283, .058, .024, .014, 60, 6, 21), tear(318, .013, .030, .010, -14, 7, 5), tear(305, .034, .013, .009, 10, 5, 12), tear(112, .020, .038, .019, -20, 8, 31), tear(210, .018, .030, .013, 12, 7, 44), tear(252, .030, .017, .011, 40, 6, 58)]
np.save(P / 'work/tmp/hol.npy', np.array(HOL, object), allow_pickle=True); asp = np.array([.0052, .30]); m_ = Part('Mantle', CLOTH); EX = [((a + dr * v + k * w * (.75 + .35 * v)) % 360, v) for a, w, d, dr, v0_ in FOLDS for k in (0, 1.7) for v in ((.34, .62, .86) if v0_ < .2 else (.55, .84))]; cloth(m_, mantle, [COL, HEM, *HOL], asp, 360., lo=.075, th=.0065, seed=11, fray=.0024, extra=EX); m_.done(); CH['Mantle'] = {'v': [.30, .66, 1.06], 'u': [0, 47, 92, 137, 180, 223, 268, 313]}
MP = lambda u, v: mantle(np.array([float(u)]), np.array([float(v)]))[0][0]
# ---- loin cloth: a pleated strip in front, a wider one behind
def fronty(z, sg, hw=.075):
    """how far the body reaches forward (sg -1) or back (+1) within the strip's width"""
    x = np.linspace(-hw, hw, 13); d = T.ray(np.c_[x, np.full(13, sg * .6), np.full(13, z)], (0, -sg, 0), 1.2)[0]; y = sg * (.6 - d); y = y[np.isfinite(y)]; return (y.min() if sg < 0 else y.max()) if len(y) else np.nan
def strip(name, sg, W0, W1, z0, z1, pleats, seed, off):
    zz = np.linspace(z0, z1 - .06, 60); y = np.array([fronty(z, sg) if z > 1.02 else np.nan for z in zz]); y = np.interp(zz[::-1], zz[np.isfinite(y)][::-1], y[np.isfinite(y)][::-1])[::-1]; y = y if sg > 0 else -y; y = np.maximum.accumulate(y[:]) if 0 else y; pk = np.argmax(y); y[pk:] = np.maximum(y[pk:], y[pk] - .02 * (zz[pk] - zz[pk:]) / .4); y = gaussian_filter(np.r_[[y[0]] * 6, y], 3)[6:]; y = (y + off) * sg; H_ = z0 - z1; hw = lambda v: W0 / 2 + (W1 - W0) / 2 * v
    def S(u, v, fine=False):
        u, v = np.asarray(u, float), np.asarray(v, float); z = z0 - H_ * v; x = u * hw(v); yy = np.interp(-z, -zz, y) ; g = .12 + .88 * ss(.03, .32, v); h = -.012 * ss(.10, 0, v)
        for c, w, d, dr in pleats: h = h + d * np.exp(-((u - c - dr * v) / w) ** 2) * g
        n = np.zeros((len(u), 3)); e = 1e-3; dh = 0
        for c, w, d, dr in pleats: dh = dh + d * np.exp(-((u - c - dr * v) / w) ** 2) * g * (-2 * (u - c - dr * v) / w ** 2)
        n[:, 1] = sg; n[:, 0] = -dh / hw(v); n = un(n)
        if fine: h = h + wavy(np.c_[u, v * 2.2], 8, .0009, seed, 7.) + wavy(np.c_[u * 1.4, v * 5], 8, .0007, seed + 1, 12.)
        return np.c_[x + .010 * np.sin(2.4 * v + seed) * v, yy + sg * h, z], n
    r = np.random.default_rng(seed); bot = []; nb = 9
    for i, u in enumerate(np.linspace(1, -1, nb)): bot.append((u, 1.0 + (.045 if i % 2 else -.055) * r.uniform(.5, 1.3)))
    k = nb // 2 + (1 if seed % 2 else -1); bot[k] = (bot[k][0], .84)
    L = np.array([(-1, 0), (-.5, -.0), (0, 0), (.5, 0), (1, 0), (1.03, .2), (.98, .40), (1.02, .60), (.99, .80), *bot, (-1.02, .78), (-.97, .58), (-1.02, .38), (-.99, .18)]); p = Part(name, CLOTH); cloth(p, S, [L, hole(.35 if sg < 0 else -.4, .80, .14, .035, 5, seed)], (W0 / 2 * 1.05, H_), None, lo=.30, th=.0065, seed=seed, fray=.0020, extra=[(c + dr * v, v) for c, w, d, dr in pleats for v in (.09, .30, .52, .73)] + [((a[0] + b[0]) / 2 + (a[3] + b[3]) / 2 * v, v) for a, b in zip(pleats, pleats[1:]) for v in (.09, .30, .52, .73, .90)]); p.done(); return S
SF_ = strip('LoinF', -1, .118, .138, 1.205, .715, [(-.72, .19, .017, .04), (-.20, .17, .021, -.05), (.30, .19, .018, .06), (.78, .17, .016, -.03)], 21, .012); SB_ = strip('LoinB', 1, .152, .182, 1.205, .705, [(-.78, .16, .018, .03), (-.35, .15, .022, .05), (.08, .14, .017, -.04), (.45, .16, .022, .05), (.84, .14, .016, -.02)], 32, .014)
CH['LoinF'] = {'v': [.0, .30, .55, .78, 1.03], 'u': [-.55, .55]}; CH['LoinB'] = {'v': [.0, .30, .55, .78, 1.03], 'u': [-.55, .55]}
# ------------------------------------------------------------------ gold
TR = Trunk(T, 1.10, 1.70, 160, 240, (3, 4), .30)
def ring(a, z, off): return TR.pt(a, z, off)
def rope(c, r, turns, n, S=7, strands=2, gap=.62, closed=True, up=(0, 0, 1)):
    """a cord twisted from strands, as detailed tubes"""
    c = np.asarray(c, float); t, a, b = frames(c, up, closed); ph = np.linspace(0, 2 * PI * turns, len(c), endpoint=not closed); o = []
    for k in range(strands): q = ph + 2 * PI * k / strands; o.append(tube(c + (np.cos(q)[:, None] * a + np.sin(q)[:, None] * b) * r * gap, r * .60, S, up, closed))
    return o
def knob(c, r, n, sq=1.): 
    n = un(n); a = un(np.cross(n, [.3, .2, .9])); b = np.cross(n, a); rows = [[c + (a * math.cos(t) + b * math.sin(t)) * r * math.cos(e) + n * r * sq * math.sin(e) for t in np.linspace(0, 2 * PI, 12, endpoint=False)] for e in np.linspace(-.5, 1.35, 7)]; v, f = grid(rows, cap1=True); return v, outward(v, f)
# ---- belt, 12 cm high: two rolled rims, red stones between gold bars, a round stone in front
ZB, HB = 1.245, .118; b_ = Part('Belt', GOLD); st = Part('Stone', RED); NA = 32; A = np.linspace(0, 2 * PI, NA, endpoint=False); PR = [(.480, -.036), (.500, .016), (.445, .0215), (.375, .0165), (.330, .0135), (-.330, .0135), (-.375, .0165), (-.445, .0215), (-.500, .016), (-.480, -.036)]
rows = np.array([[ring(a, ZB + h * HB, o + .003) for a in A] for h, o in [PR[i] for i in (0, 1, 2, 4, 5, 7, 8, 9)]]); v, f = grid(rows[::-1]); f = f if np.einsum('i,i', np.cross(v[f[70][1]] - v[f[70][0]], v[f[70][2]] - v[f[70][0]]), v[f[70][0]] * [1, 1, 0]) > 0 else [q[::-1] for q in f]; b_.add('lo', v, f)
Ah = np.linspace(0, 2 * PI, 400, endpoint=False)
def band(prof, hh=None): v, f = grid(np.array([[*[ring(Ah, ZB + h * HB, o)]] for h, o in prof]).reshape(len(prof), -1, 3)[::-1]); k = 900; f = f if (np.cross(v[f[k][1]] - v[f[k][0]], v[f[k][2]] - v[f[k][0]]) @ (v[f[k][0]] * [1, 1, 0])) > 0 else [q[::-1] for q in f]; b_.add('hi', v, f)
band([(.31, .004), (.32, .011), (-.32, .011), (-.31, .004)]); per = np.linalg.norm(np.diff(np.vstack([ring(Ah, ZB, .012), ring(Ah[:1], ZB, .012)]), axis=0), axis=1); cum = np.r_[0, np.cumsum(per)]; AL = lambda s: np.interp(s % cum[-1], cum, np.r_[Ah, 2 * PI])
for sg in (1, -1):
    for (h, r_o, o) in ((.415, .0085, .014), (.480, .0050, .013), (.345, .0045, .0125)):
        for v, f in rope(ring(Ah, ZB + sg * h * HB, o), r_o, 46 if r_o > .006 else 70, 400): b_.add('hi', v, f)
NS = 14; slot = cum[-1] / NS; rb = np.random.default_rng(3)
def slab(p, s0, s1, h0, h1, o0, o1, bev, k):
    """a rounded block on the belt between arc places and heights"""
    g = []
    for ins, o in ((0, o0), (0, o1 - bev), (bev, o1), (bev * 2.6, o1 + bev * .35)):
        r = []
        for x, y in [(s0 + ins, h0 + ins), (s1 - ins, h0 + ins), (s1 - ins, h1 - ins), (s0 + ins, h1 - ins)]: r.append((x, y))
        q = []; 
        for i in range(4): a_, b__ = np.array(r[i]), np.array(r[(i + 1) % 4]); q += [a_ + (b__ - a_) * t for t in np.linspace(0, 1, 6, endpoint=False)]
        q = np.array(q); g.append(ring(AL(q[:, 0]), ZB + q[:, 1], o))
    v, f = grid(np.array(g), cap1=True); p.add(k, v, outward(v, f))
for i in range(NS):
    c = i * slot
    if i: w = slot * rb.uniform(.27, .33); slab(st, c - w, c + w, -.029, .029, .006, .0175, .0045, 'hi')
    for d in (-.155, .155): x = c + slot * (.5 + d * .55); slab(b_, x - .0052, x + .0052, -.034, .034, .006, .0185, .0025, 'hi')
    for hz in (-.021, 0, .021): a_ = AL(c + slot * .5); v, f = knob(ring(a_, ZB + hz, .015), .0062, ring(a_, ZB, .05) - ring(a_, ZB, 0)); b_.add('hi', v, f)
c0 = ring(0., ZB, .013); nf = np.array([0, -1., 0]); disc = lambda r, d, n: [c0 + nf * d + r * np.array([math.cos(t), 0, math.sin(t)]) for t in np.linspace(0, 2 * PI, n, endpoint=False)]
for k, n in (('hi', 40), ('lo', 10)):
    v, f = grid(np.array([disc(.041, -.012, n), disc(.043, .006, n), disc(.036, .012, n), disc(.030, .006, n)])); b_.add(k, v, outward(v, f) if 0 else (f if (np.cross(v[f[n][1]] - v[f[n][0]], v[f[n][2]] - v[f[n][0]]) @ (nf + .2 * un(v[f[n][0]] - c0))) > 0 else [q[::-1] for q in f])); R_ = [(.031, .004), (.027, .012), (.016, .018)] if k == 'lo' else [(.031 * math.cos(e), .004 + .016 * math.sin(e)) for e in np.linspace(0, 1.45, 10)]; v, f = grid(np.array([disc(r, d, n) for r, d in R_]), cap1=True); f = f if (np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]]) @ nf) > 0 else [q[::-1] for q in f]; st.add(k, v, f)
for i in range(14): t = 2 * PI * i / 14; v, f = knob(c0 + nf * .010 + .0395 * np.array([math.cos(t), 0, math.sin(t)]), .0050, nf); b_.add('hi', v, f)
b_.done(); st.done()
# ---- two chains, each from the belt in front over the shoulder to the belt behind; they hang as tight strings
c_ = Part('Chain', GOLD)
def string(x):
    zz = np.linspace(ZB + .045, 1.72, 60); o = []
    for sg in (-1, 1): d = T.ray(np.c_[np.full(60, x), np.full(60, sg * .6), zz], (0, -sg, 0), 1.2)[0]; o.append(np.c_[sg * (.6 - d), zz])
    fr, bk = o; top = np.array([[0, 1.775]]); pts = np.vstack([fr[np.isfinite(fr[:, 0])], bk[np.isfinite(bk[:, 0])][::-1]]); xx = np.linspace(-.10, .12, 23); d = T.ray(np.c_[np.full(23, x), xx, np.full(23, 2.2)], (0, 0, -1), 1.2)[0]; ov = np.c_[xx, 2.2 - d]; ov = ov[np.isfinite(d)]; ov = ov[ov[:, 1] > 1.6]; pts = np.vstack([pts, ov]); from scipy.spatial import ConvexHull; h = pts[ConvexHull(pts).vertices]; i = np.lexsort((h[:, 1], h[:, 0])); a0 = np.argmin(np.hypot(*(h - fr[0]).T)); h = np.roll(h, -a0, 0); h = h if h[1][1] > h[0][1] + 1e-6 or len(h) < 3 else np.vstack([h[:1], h[:0:-1]]); e = np.argmin(np.hypot(*(h - bk[0]).T)); h = h[:e + 1]; p = np.c_[np.full(len(h), x), h]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = np.linspace(0, L[-1], 200); q = np.stack([np.interp(s, L, p[:, i]) for i in range(3)], 1); q = np.vstack([q[:1]] * 1 + [gaussian_filter(q[:, i], 3, mode='nearest') for i in range(0)]) if 0 else np.stack([gaussian_filter(q[:, i], 4, mode='nearest') for i in range(3)], 1); t = un(np.gradient(q, axis=0)); n = np.cross(t, [1., 0, 0]); n = n * np.sign((n * (q - [x, 0, 1.45])).sum(1))[:, None]; return q + n * .013, n, s
for sg in (1, -1):
    c, n, s = string(sg * .082); L = s[-1]; at_ = lambda z: [np.stack([np.interp(z, s, m[:, i]) for i in range(3)], -1) for m in (c, n)]
    lk = .0265; nl = int(L / lk); X_ = np.array([1., 0, 0])
    for i in range(nl):                                      # links in turn flat and on edge
        z = (i + .5) * L / nl; p, m = at_(np.array([z])); p, m = p[0], un(m[0]); tg = un(at_(np.array([z + .004]))[0][0] - at_(np.array([z - .004]))[0][0]); fl = i % 2 == 0; ax = X_ if fl else m * .92 + X_ * .38; ax = un(ax - tg * (ax @ tg)); w = .0125 if fl else .0088; k = np.linspace(0, 2 * PI, 22, endpoint=False); lp = np.array([p + tg * .0205 * np.sign(math.cos(q)) * abs(math.cos(q)) ** .75 + ax * w * np.sign(math.sin(q)) * abs(math.sin(q)) ** .8 for q in k]); v, f = tube(lp, .0045, 8, np.cross(tg, ax), True); c_.add('hi', v, f)
    N = 20; zs = np.linspace(0, L, N + 1); p, m = at_(zs); w = np.where(np.arange(N + 1) % 2 == 0, .0165, .0120); r = np.stack([p - X_ * w[:, None] - m * .004, p + m * .0085, p + X_ * w[:, None] - m * .004, p - m * .0075], 1); v, f = grid(r); f = [q for q in f]; c_.add('lo', v, outward(v, f))
c_.done()
# ---- braided armlets and ankle rings
def bracelet(part, L, x0, x1, off, nr, lo_s, seed, th=.0095, hold=1.):
    """rows of twisted cord side by side round a limb, bound by knobs"""
    a = np.linspace(0, 2 * PI, 120, endpoint=False); xs = x0 + (x1 - x0) * (np.arange(nr) + .5) / nr; w = (x1 - x0) / nr; base = gaussian_filter(L.R(np.linspace(x0, x1, 9)[:, None], a[None]).max(0), 5, mode='wrap') + off; r = np.random.default_rng(seed); tl = r.uniform(-.006, .006, 2); g = lambda a_, d: np.interp(a_ % (2 * PI), np.r_[a, 2 * PI], np.r_[base, base[0]]) + d
    # a rough plait: ten thin strands of uneven thickness run to and fro across the ring, over and under each other, pulled out of line everywhere; flat nuggets and knots between them; no regular twist (review of STOP B, point 4)
    A2 = np.linspace(0, 2 * PI, 200, endpoint=False); g2 = lambda d: np.interp(A2, np.r_[a, 2 * PI], np.r_[base, base[0]]) + d
    for i in range(10):
        k = [4, 5, 4, 6, 5][i % 5]; ph = 2 * PI * i / 10 * (1 if i % 2 else -1) + r.uniform(-.5, .5); sl = wavy(np.c_[np.cos(A2), np.sin(A2)], 6, .55, 1000 * seed + i, 2.2); y = np.sin(k * A2 + ph + sl) ; y = np.sign(y) * np.abs(y) ** .8 + wavy(np.c_[np.cos(A2), np.sin(A2)], 6, .16, 2000 * seed + i, 5.); up_ = .5 + .5 * np.sin(2 * k * A2 + 2 * ph + 1.6 * i + sl); c = L.point(x0 + (x1 - x0) * (.5 + .40 * np.clip(y, -1.05, 1.05)) + tl[0] * np.cos(A2) + tl[1] * np.sin(A2), A2, g2(th * (.42 + .62 * up_)))
        rr = r.uniform(.0040, .0062) * (1 + wavy(np.c_[np.cos(A2), np.sin(A2)], 7, .26, 3000 * seed + i, 7.)); v, f = tube(np.vstack([c, c[:1]]), np.r_[rr, rr[:1]], 10, np.asarray(L.t[len(L.t) // 2], float)); part.add('hi', v + wavy(v / .1, 9, .0009, seed * 7 + i, 16.)[:, None] * un(v - L.point(np.full(len(v), (x0 + x1) / 2), np.zeros(len(v)), 0.).mean(0)), f)
    for i in range(30): b = r.uniform(0, 2 * PI); x = x0 + (x1 - x0) * r.uniform(.06, .94); R0 = r.uniform(.0034, .0078); p, o = L.point(x, b, g(b, th * r.uniform(.70, 1.15))), L.point(x, b, 0.); v, f = knob(p, R0, p - o, r.uniform(.45, .8)); part.add('hi', p + (v - p) * (1 + wavy((v - p) / R0, 6, .30, 100 * seed + i, 1.8))[:, None], f)
    al = np.linspace(0, 2 * PI, lo_s, endpoint=False); m = (x0 + x1) / 2; R_ = [L.point(x + tl[0] * np.cos(al) + tl[1] * np.sin(al), al, g(al, d)) for x, d in ((x0 + .003, -min(.046, float(base.min()) * .92)), (x0 + .001, th * .8), (m - (x1 - x0) * .17, th * 1.45), (m, th * 1.05), (m + (x1 - x0) * .17, th * 1.45), (x1 - .001, th * .8), (x1 - .003, -min(.046, float(base.min()) * .92)))]; v, f = grid(R_); q = f[2 * lo_s]; o = L.point(m, 0., 0.); f = f if np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) @ (v[q].mean(0) - o) > 0 else [z[::-1] for z in f]; part.add('lo', v, f)
ARM, LEG = {}, {}
for k in 'LR':
    s, e, w = (J[b + '.' + k] for b in ('upperarm01', 'lowerarm01', 'wrist')); ARM[k] = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.085); s, e, w = (J[b + '.' + k] for b in ('upperleg01', 'lowerleg01', 'foot')); LEG[k] = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.13)
a_ = Part('Armlet', GOLD); g_ = Part('AnkleRing', GOLD)
for i, k in enumerate('LR'): bracelet(a_, ARM[k], .168, .262, .000, 4, 13, 40 + i); lk = LEG[k].len; bracelet(g_, LEG[k], lk - .098, lk - .012, .000, 4, 12, 50 + i, .0088)
a_.done(); g_.done()
# ---- star-shaped knee guards, tied on with gold cords
for i, k in enumerate('LR'):
    p = Part('Knee.' + k, GOLD); kn = J['lowerleg01.' + k]; L = LEG[k]; xk = np.linalg.norm(kn - J['upperleg01.' + k]); sd = np.random.default_rng(70 + i); fw = np.array([0, -1., 0]); up = np.array([0, 0, 1.]); sx = np.array([1., 0, 0]); rk = float(L.R(np.array([xk]), np.array([0.]))[0]); c = kn + fw * (rk - .008); 
    def dome(a, e): return c + (sx * math.cos(a) * .074 + up * math.sin(a) * .080) * math.cos(e) + fw * (.040 * math.sin(e) - .046 * abs(math.cos(a)) ** 2 * math.cos(e) ** 2 * .8)
    for q, (na, ne) in (('hi', (72, 20)), ('lo', (12, 3))):
        E_ = np.linspace(-.30 if q == 'hi' else 0., 1.25 if q == 'hi' else 1.05, ne); g = np.array([[dome(a, max(e, 0)) - (fw * .012 if e < 0 or (q == 'lo' and e == 0) else 0) for a in np.linspace(0, 2 * PI, na, endpoint=False)] for e in E_])
        if q == 'lo': g = np.vstack([(c + (g[:1] - c) * [.45, 0, .45] - fw * .050), g])          # closed behind the knee
        if q == 'hi': cc_ = c + fw * -.02; d = un(g - cc_); g = g + d * (.0045 * wavy(d, 8, 1., 80 + i, 9.) * .6 + .0030 * np.maximum(wavy(d, 8, 1., 90 + i, 17.), -.3))[..., None]
        v, f = grid(g, cap1=True); f = f if np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]]) @ fw > 0 else [z[::-1] for z in f]; p.add(q, v, f)
    SP = [(90, 84, .046, .034), (-90, 22, .096, .033), (90, 18, .052, .034), (28, 16, .054, .034), (152, 16, .052, .034), (-32, 14, .052, .032), (-148, 14, .054, .032)]      # one to the front, one long down, five round the boss
    for a, e, l, r in SP:
        a, e = math.radians(a + sd.uniform(-8, 8)), math.radians(e); l *= sd.uniform(.88, 1.12); b = dome(a, e); d = un((sx * math.cos(a) + up * math.sin(a)) * math.cos(e) + fw * (math.sin(e) * .9 + .22)); u_ = un(np.cross(d, fw if e < 1 else sx)); w_ = np.cross(d, u_); bend = -up * l * .08 + u_ * l * sd.uniform(-.10, .10)
        for q, n, m in (('hi', 18, 12), ('lo', 5, 2)):
            t_ = np.linspace(0, 1, m + 1)[:-1]; g = [[b - d * .026 + d * (l + .026) * t + bend * t * t + (u_ * math.cos(z) * 1.06 + w_ * math.sin(z) * .78) * r * (1 - t) ** (.95 if q == 'hi' else .9) * (1 + (.10 * math.sin(3 * z + 5 * t + a) + .05 * math.sin(7 * z + 11 * t) if q == 'hi' else 0)) for z in np.linspace(0, 2 * PI, n, endpoint=False)] for t in t_]; v, f = grid(g); tip = len(v); v = np.vstack([v, b + d * l + bend]); f += [[(m - 1) * n + z, (m - 1) * n + (z + 1) % n, tip] for z in range(n)]; f = f if np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]]) @ (v[f[0]].mean(0) - b - d * .3 * l) > 0 else [z[::-1] for z in f]; p.add(q, v, f)
    a = np.linspace(0, 2 * PI, 90, endpoint=False); base = lambda x, a_: gaussian_filter(L.R(np.linspace(x - .012, x + .012, 5)[:, None], np.asarray(a_)[None]).max(0), 2, mode='wrap')
    for j, (dx, tl, rr) in enumerate(((-.042, .016, .0072), (-.020, .006, .0085), (.004, -.004, .0085), (.028, -.016, .0072))):
        cp = L.point(xk + dx + tl * np.cos(a) + .002 * np.sin(3 * a + j), a, base(xk + dx, a) + .0065 + .004 * np.cos(a) ** 2)
        for v, f in rope(cp, rr, 13, 90, 7, 2, .55, True, up=L.t[80]): p.add('hi', v, f)
    al = np.linspace(0, 2 * PI, 12, endpoint=False); R_ = [L.point(xk + dx + .010 * np.cos(al) * (1 if dx < 0 else -1), al, base(xk + min(max(dx, -.045), .034), al) + o) for dx, o in ((-.047, -.034), (-.047, .013), (-.012, .0165), (.014, .0165), (.035, .012), (.035, -.034))]; v, f = grid(R_); q = f[24]; f = f if np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) @ (v[q].mean(0) - L.point(xk, 0., 0.)) > 0 else [z[::-1] for z in f]; p.add('lo', v, f); p.done()
# ------------------------------------------------------------------ hair: a few long pale locks, thin, each with its own fall
h_ = Part('Hair', HAIR)
def lock(q, w, seed, free=0):
    """q: points in head space; the first len(q)-free lie on the skull"""
    q = np.asarray(q, float) + PIV; r = np.random.default_rng(seed); c = spline(q, 40); on = np.linspace(0, 1, 40) < 1 - free; d, _, p, _, n = HT.near(c, .3); sg = ((c - p) * n).sum(1); n = np.where((sg < 0)[:, None], n, n); c = np.where((on | (sg < .006))[:, None], p + un(n) * .0046, c); c = np.stack([gaussian_filter(c[:, i], 2.0, mode='nearest') for i in range(3)], 1); out = un(np.stack([gaussian_filter(n[:, i], 4, mode='nearest') for i in range(3)], 1)); t = un(np.gradient(c, axis=0)); out = un(out - t * (out * t).sum(1)[:, None]); s = np.cross(t, out); u = np.linspace(0, 1, 40); W = w * np.interp(u, [0, .10, .26, .55, .8, 1], [.30, .80, 1, .86, .50, .05]); c = c - out * (np.interp(u, [0, .10], [.0065, 0]))[:, None]      # the root is thin and lies in the skin
    ku = np.r_[0, np.linalg.norm(np.diff(t, axis=0), axis=1)]; ku = gaussian_filter(ku, 1.5); cu_ = np.cumsum(.35 / 40 + ku / ku.sum()); i = np.interp(np.linspace(0, 1, 7), (cu_ - cu_[0]) / (cu_[-1] - cu_[0]), np.arange(40)).round().astype(int); i[0], i[-1] = 0, 39; g = np.stack([c[i] - s[i] * W[i, None] - out[i] * .0022, c[i] + out[i] * (.0009 + W[i, None] * .06), c[i] + s[i] * W[i, None] - out[i] * .0022], 1); 
    for _ in range(25):                                         # the flat lock follows the round of the skull: its edges, and the middle of every link, lie on the skin
        tt = np.linspace(0, 6, 25); lo_ = np.minimum(tt.astype(int), 5); fr = tt - lo_; y = g[lo_] * (1 - fr)[:, None, None] + g[lo_ + 1] * fr[:, None, None]; y_ = y.reshape(-1, 3); d_, _, q_, _, nn = HT.near(y_, .06); so = np.where(((y_ - q_) * nn).sum(1) < 0, -d_, d_).reshape(-1, 3); wn = np.array([.0016, .0032, .0016]) * np.interp(tt, [0, .5], [-1.2, 1])[:, None]; de = np.maximum(wn - so, 0); de[d_.reshape(-1, 3) > .05] = 0
        if de.max() < .0003: break
        for r_ in range(7): w_ = np.maximum(1 - np.abs(tt - r_), 0)[:, None]; g[r_] += out[i[r_]] * (de * w_ / .75).max(0)[:, None].clip(0, .01)
    v, f = grid(g, cap0=True, cap1=True); h_.add('lo', v, outward(v, f))
    m_ = max(9, int(W.max() / .0009))      # a flat lock of many fine hairs, some of them short: the lock thins out to its end
    for k in range(m_):
        o = (k + .5) / m_ * 2 - 1 + r.uniform(-.04, .04); cr = c + s * (W * o)[:, None] * (1 + .05 * np.sin(5 * u + k)[:, None]) + out * (.0002 + W * .05 * (1 - o * o))[:, None] + s * (r.uniform(.0003, .0010) * np.sin(r.uniform(3, 7) * u + 2.1 * k + seed))[:, None]; e = r.uniform(.72, 1.02); m = int(40 * min(e, 1)); rr = np.full(m, r.uniform(.0007, .0013)) * np.interp(np.linspace(0, 1, m), [0, .85, 1], [1, .7, .05]); v, f = tube(cr[:m], rr, 6, out[0]); h_.add('hi', v, f)
    v, f = grid(np.stack([c - s * W[:, None] * .97 - out * .0012, c + out * (W[:, None] * .04 - .0006), c + s * W[:, None] * .97 - out * .0012], 1), cap0=True, cap1=True); h_.add('hi', v, outward(v, f))      # the lock itself under its hairs
# temples: a long one before the ear and a thin one behind it, no mirror pair; nape: two groups, a broad lock with a thin one beside it, and single strands; every path one soft bow
lock([(.060, -.066, .140), (.086, -.074, .098), (.0985, -.074, .046), (.1005, -.070, -.016), (.0985, -.062, -.104)], .0088, 6, .45); lock([(.074, -.026, .132), (.097, -.030, .086), (.1045, -.030, .036), (.1050, -.031, -.006), (.1010, -.030, -.050)], .0044, 10, .40)
lock([(-.058, -.050, .144), (-.088, -.062, .098), (-.0995, -.066, .040), (-.1005, -.066, -.020), (-.0980, -.060, -.082)], .0070, 4, .45); lock([(-.070, -.016, .134), (-.096, -.022, .088), (-.1045, -.028, .036), (-.1050, -.034, -.020), (-.1015, -.038, -.092)], .0050, 8, .40)
for j, (x0, x1, l, w, y0, z0, bow) in enumerate(((-.064, -.076, .205, .0150, .016, .152, -.004), (-.048, -.050, .160, .0048, .036, .150, -.002), (-.004, -.010, .240, .0180, .002, .172, -.004), (.016, .020, .175, .0052, .034, .162, .003), (.056, .060, .215, .0125, .014, .156, .004), (.074, .090, .150, .0050, .022, .140, .003))):
    x1 *= .92; yk = math.sqrt(1 - (x1 / .108) ** 2)      # the round of the skull: a lock at the side lies further forward
    lock([(x0 * .85, y0, z0), (x0 + bow * .5, max(y0 + .034, .044), .146 - .3 * max(.150 - z0, 0)), ((x0 + x1) / 2 + bow, .086 * yk, .085), (x1 + bow * .8, .097 * yk, .040), (x1 + bow * .6, .0955 * yk, .005), (x1 + bow * .3, .088 * yk, .150 - l), (x1, .081 * yk, .120 - l)], w, 20 + j, .42)
h_.done()
# ------------------------------------------------------------------ loose ends of the bandages
# loose bandage ends: left off, in the game mesh they read as stiff hooks (review of STOP A, point 5)
# ------------------------------------------------------------------ joints of the cloth
ch = {}
for i, u in enumerate(CH['Mantle']['u']): ch[f'B_Mantle{"ABCDEFGH"[i]}'] = ('B_Spine1', [MP(u, v).tolist() for v in CH['Mantle']['v']])
for n, S in (('LoinF', SF_), ('LoinB', SB_)):
    for i, u in enumerate(CH[n]['u']): ch[f'B_{n}{"AB"[i]}'] = ('B_Pelvis', [S(np.array([u]), np.array([v]))[0][0].tolist() for v in CH[n]['v']])
for n, q in (('HairL', [(.0995, -.070, .020), (.099, -.062, -.100)]), ('HairR', [(-.1020, -.066, .016), (-.0995, -.060, -.080)]), ('HairB', [(0, .094, .020), (0, .090, -.075)])): ch['B_' + n] = ('B_Head', (np.array(q) + PIV).tolist())
(P / 'work/chains.json').write_text(json.dumps({'ch': ch, 'grid': CH})); OUT['hi'].save(P / 'work/gear_hi.npz'); OUT['lo'].save(P / 'work/gear_lo.npz'); np.savez(P / 'work/gear_at.npz', **AT)
for k in ('lo', 'hi'): print(k, {n: len(tri(q[1])) for n, q in OUT[k].p.items()}, 'sum', sum(len(tri(q[1])) for q in OUT[k].p.values()))
if 'pic' in sys.argv:
    sk = Mesh.load(P / 'work/skin.npz').p['Skin']; col = np.load(P / 'work/skin_w.npz')['col']; al = Mesh.load(P / 'work/head.npz'); hv, hf, hc = al.tris(); C = []
    for k in ('hi', 'lo'):
        gv, gf, gc = OUT[k].tris(); vv = np.vstack([sk[0], hv, gv]); ff = np.vstack([tri(sk[1]), hf + len(sk[0]), gf + len(sk[0]) + len(hv)]); cc_ = np.vstack([col, hc, gc])
        for a in (0, 40, 90, 180): C.append(view(vv, ff, cc_, a, 2, at=(0, -.02, 1.02), size=2.15, res=1000, wh=.62))
        if k == 'hi': D_ = [view(vv, ff, cc_, a, e, at=q, size=s_, res=760) for a, e, q, s_ in ((0, 5, (0, 0, 1.70), .95), (35, 15, (0, 0, 1.70), .95), (180, 10, (0, 0, 1.70), .95), (20, 5, (0, 0, 1.24), .55), (25, 5, J['lowerleg01.L'], .40), (90, 0, J['lowerleg01.R'], .40))]
    sheet(C, 4, P / 'work/tmp/gear.png'); sheet(D_, 3, P / 'work/tmp/gear2.png')
