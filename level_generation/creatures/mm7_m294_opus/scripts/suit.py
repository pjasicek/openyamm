"""Step 1c: the clothes that lie on the body, as offsets of the body surface: tunic with sleeves, collar and skirt in one skin, leggings. Panels, cords and folds are fields on that skin.
Writes work/suit.npz (detailed). low.py uses the same shells without the small relief."""
from scipy.spatial import cKDTree
from limb import *
rg = np.load(P / 'work/body_rig.npz'); J = {str(n): j for n, j in zip(rg['bn'], rg['J'])}; JT = {str(n): j for n, j in zip(rg['bn'], rg['JT'])}; bn = [str(x) for x in rg['bn']]; PI = math.pi
PURPLE, BLACK, LEG = (.36, .14, .38), (.15, .145, .155), (.135, .13, .14)
B0 = Mesh.load(P / 'work/body.npz').p['Body']; W_ = rg['W']; sel = lambda *k: W_[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1)
at = np.c_[sel('shoulder01', 'upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'), sel('head', 'neck'), sel('upperleg', 'lowerleg', 'foot', 'toe')]
bv, bf, ba = cc(B0[0], np.asarray(B0[1]), 1, at); bf = np.asarray(bf); BT = tri(bf); BODY = Tree(bv, BT); bed = edges(bf)
MX = lambda X: (np.asarray(X, float) - 705) / 2.5 * 1.245e-3; MZ = lambda Y: (1447 - 230 - np.asarray(Y, float) / 2.5) * 1.245e-3      # a crop of the front master, 2.5 times enlarged -> metres
NECK_Z = 1.460                                                         # top of the collar in front; it rises behind
ARM = {}
for k in 'LR':
    s, e, w = (J[b + '.' + k] for b in ('upperarm01', 'lowerarm01', 'wrist')); h = JT['wrist.' + k]; T_ = Tree(bv, BT); A = Limb([s + (s - e) * .10, s, (s + e) / 2 , e, (e + w) / 2, w, w + (w - e) * .15], (0, -1, 0), T_, rmax=.06); A.L -= np.linalg.norm(s + (s - e) * .10 - s); A.Le = np.linalg.norm(e - s); A.Lw = A.Le + np.linalg.norm(w - e); ARM[k] = A
_br = bv[(ba[:, 0] < .2) & (np.abs(bv[:, 2] - 1.245) < .04)]; NIP = [_br[(_br[:, 0] * k > .02)][_br[(_br[:, 0] * k > .02)][:, 1].argmin()] for k in (1, -1)]      # the cloth rounds the bust off
def taut(v, f, off, mask, rounds=14, it=6):
    """cloth over the body: smoothed where mask is, never nearer than off: it bridges the hollows"""
    ed = edges(f)
    for _ in range(rounds):
        v = smooth(v, ed, it, .5, mask); d, _, q, _, n = BODY.near(v, .05); so = ((v - q) * n).sum(1); o_ = off - .0105 * np.max([np.exp(-(((v - c) / [.030, .040, .030]) ** 2).sum(1)) for c in NIP], axis=0); lo = so < o_; v = np.where(lo[:, None], q + n * o_[:, None], v)
    return v
def hull_r(z, n=240):
    """outline of trunk or both thighs at a height, as the radius of its convex hull round x = 0"""
    m = (np.abs(bv[:, 2] - z) < .009) & (ba[:, 0] < .3); p = bv[m][:, :2]; from scipy.spatial import ConvexHull
    h = p[ConvexHull(p).vertices]; c = np.array([0, (h[:, 1].min() + h[:, 1].max()) / 2]); a = np.linspace(0, 2 * PI, n, endpoint=False); d = np.stack([np.sin(a), -np.cos(a)], 1); q = h - c; r = np.full(n, 1.)
    for i in range(len(q)):
        u, w = q[i], q[(i + 1) % len(q)]; nn = np.array([w[1] - u[1], u[0] - w[0]]); dd = nn @ u; den = d @ nn; ok = den > 1e-9; r = np.where(ok, np.minimum(r, dd / np.where(ok, den, 1)), r)
    return c[1], r
SKZ = .955
class Skirt:
    """r(a, z) below the hips"""
    def __init__(s):
        s.z = np.linspace(.66, .98, 33); C, R = zip(*[hull_r(z) for z in s.z]); s.yc = gaussian_filter(np.array(C), 3); R = np.array(R); R = np.array([np.interp(np.linspace(0, 2 * PI, 240, endpoint=False), np.linspace(0, 2 * PI, 240, endpoint=False), r) for r in R])
        k = int(np.argmin(np.abs(s.z - .915))); m = np.maximum.accumulate(R[::-1], axis=0)[::-1]; m = np.where(s.z[:, None] < s.z[k], np.minimum(m, R[k] + .002), m); s.R = gaussian_filter(np.maximum(R, m * .8 + R * .2), (3, 5), mode=('nearest', 'wrap'))      # falls straight from the widest part of the hips, only the thighs hold it out
    def pt(s, a, z, off=0.):
        a, z, off = np.broadcast_arrays(np.asarray(a, float), z, off); r = map_coordinates(np.pad(s.R, ((0, 0), (0, 1)), mode='wrap'), [np.clip((z - s.z[0]) / (s.z[1] - s.z[0]), 0, 32), (a % (2 * PI)) / (2 * PI) * 240], order=1) + off
        return np.stack([np.sin(a) * r, np.interp(z, s.z, s.yc) - np.cos(a) * r, z], -1)
    def ang(s, p): return np.arctan2(p[:, 0], -(p[:, 1] - np.interp(p[:, 2], s.z, s.yc)))
SK = Skirt()
def hem(a):
    """height of the hem: even, with the long point in front"""
    x = np.sin(a) * .17; fr = np.cos(a) > 0; pt = np.clip(1 - np.abs(x) / .046, 0, 1); return .808 - .006 * np.cos(a) - fr * .088 * pt ** .92
SKOFF = lambda z: .0045 + .0040 * ss(.95, .82, z)
def skfold(a, z): return ss(.915, .80, z) * (.0034 * np.sin(a * 11 + .8 * np.sin(2 * a)) + .0018 * np.sin(a * 17 + 1.3)) * (1 - .75 * np.exp(-(wrap_(a) / .38) ** 2))          # soft folds of the hanging hem
def wrap_(a): return (np.asarray(a) + PI) % (2 * PI) - PI
def tunic(rows=16):
    """the plain skin: torso, sleeves and neck from the body, the skirt hung on the ring at the hips. v, f, ring rows"""
    ax = np.maximum(ARM['L'].local(bv)[0] * (bv[:, 0] > 0), ARM['R'].local(bv)[0] * (bv[:, 0] < 0)); isarm = ba[:, 0] > .5
    lw = ARM['L'].Lw - .010; keep_ = np.minimum(np.where(isarm, lw - ax, .05), np.where(isarm, .05, bv[:, 2] - SKZ)); nk = -(bv[:, 2] - (NECK_Z + (bv[:, 1] + .06) * .22)); keep_ = np.minimum(keep_, np.where(isarm, .05, nk)); keep_ = np.where(isarm & (ax > lw + .03), -.05, keep_)
    n = vnorm(bv, BT); v = bv + n * .0035; m = ss(.9, .5, ba[:, 0]) * ss(.93, .97, bv[:, 2]) * ss(1.43, 1.36, bv[:, 2]); m = m * (.35 + .65 * (bv[:, 1] < .0)); v = taut(v, bf, .0032, m); v = taut(v, bf, .0032, .5 * np.ones(len(v)) * (bv[:, 2] < 1.45), 3, 2)
    v2, f2, a2 = clip(v, BT, keep_, ba); l = min((q for q in border(f2)), key=lambda q: abs(v2[q][:, 2].mean() - SKZ) + (abs(v2[q][:, 0].mean()) > .1)); l = np.array(l); a = SK.ang(v2[l])
    k = len(l); V, F = [v2], [f2]; o = len(v2); prev = l; d0 = v2[l] - SK.pt(a, v2[l][:, 2], SKOFF(v2[l][:, 2]))
    for r in range(1, rows + 1):
        t = r / rows; z = v2[l][:, 2] + (hem(a) - v2[l][:, 2]) * t; p = SK.pt(a, z, SKOFF(z) + skfold(a, z)) + d0 * [1, 1, 0] * (1 - ss(0, .3, t)); g_, _, q_, _, n_ = BODY.near(p, .05); lo = ((p - q_) * n_).sum(1) < .0045; p = np.where((lo & (z > .85))[:, None], q_ + n_ * .0045, p); V.append(p); i = o + np.arange(k); j = np.roll(np.arange(k), -1); F += [np.c_[prev[j], prev, i], np.c_[prev[j], i, i[j]]]; prev = i; o += k
    v2, f2 = np.vstack(V), np.vstack(F); f2 = f2.astype('i4'); e = edges(f2); z = v2[:, 2]; v2 = smooth(v2, e, 12, .5, ss(.905, .93, z) * ss(1.0, .975, z) * (np.r_[a2[:, 0], np.zeros(len(v2) - len(a2))] < .3))
    for sg in (1, -1):                                              # the cloth spans the bust in one round curve, no point
        q = np.nonzero((v2[:, 0] * sg > .03) & (v2[:, 0] * sg < .14) & (v2[:, 2] > 1.12) & (v2[:, 2] < 1.32) & (v2[:, 1] < 0))[0]; c = v2[q[v2[q, 1].argmin()]].copy(); u = v2 - c; d = np.hypot(u[:, 0], u[:, 2]); fr_ = np.abs(u[:, 1]) < .07
        A = lambda x, z: np.c_[np.ones(len(x)), x, z, x * x, x * z, z * z]; r_ = np.nonzero(fr_ & (d > .018) & (d < .048))[0]; k_ = np.linalg.lstsq(A(u[r_, 0], u[r_, 2]), u[r_, 1], rcond=None)[0]; i = np.nonzero(fr_ & (d < .050))[0]; v2[i, 1] += (A(u[i, 0], u[i, 2]) @ k_ - u[i, 1]) * ss(.050, .020, d[i])
    return firm(v2), f2
def firm(v):
    """the bodice is firm sewn cloth: in front it spans from breast to breast and from the bust down to the waist; its depth is closed over the hollows of a height field seen from the front"""
    from scipy.ndimage import grey_closing
    X, Z = np.arange(-.17, .1701, .004), np.arange(.98, 1.4401, .004); XX, ZZ = np.meshgrid(X, Z, indexing='ij'); t = BODY.ray(np.stack([XX, 0 * XX - .6, ZZ], -1).reshape(-1, 3), [0, 1, 0])[0].reshape(XX.shape); H = np.where(np.isfinite(t), .6 - t, np.nan); g_ = np.abs(X)[:, None] < .11 + .02 * (ZZ > 1.2); lo_ = np.nanmin(np.where(g_, H, np.nan)); H = np.where(np.isfinite(H), H, lo_); H = gaussian_filter(H, 1.2)
    n_ = 22; q = np.arange(-n_, n_ + 1) * .004; a = grey_closing(H, structure=-(q ** 2 * 1.6)[:, None]); m_ = 34; q = np.arange(-m_, m_ + 1) * .004; b = grey_closing(a, structure=-(q ** 2 * 2.4)[None]); D = gaussian_filter(np.maximum(a - H, 0) * .84 + np.maximum(b - a, 0) * .55, 2.2); D = .026 * np.tanh(D / .026)
    w = ss(.165, .115, np.abs(v[:, 0])) * ss(1.00, 1.08, v[:, 2]) * ss(1.42, 1.35, v[:, 2]) * ss(.0, -.03, v[:, 1]); d = map_coordinates(D, [(v[:, 0] + .17) / .004, (v[:, 2] - .98) / .004], order=1, mode='nearest'); print('   bodice stands off the body by at most mm', round(1000 * float((d * w).max()), 1)); return v - np.outer(d * w, [0, 1, 0])
# the black panels after the front master (its pixels): corners only, every edge straight, long points; they meet in piped seams
CORNERS = [[(410, 318), (433, 318), (459, 374), (447, 414), (468, 482), (438, 465), (426, 414), (438, 376)],
    [(431, 318), (458, 318), (583, 448), (583, 500), (512, 556), (398, 626), (510, 520), (537, 462)],
    [(530, 312), (556, 312), (613, 392), (584, 490), (580, 472), (601, 398)],
    [(592, 322), (614, 326), (604, 380), (592, 362)],
    [(455, 474), (510, 524), (464, 574), (471, 526)],
    [(581, 541), (596, 594), (500, 637), (438, 690), (430, 670), (512, 602)],
    [(434, 610), (456, 602), (448, 657), (432, 673), (420, 645)],
    [(486, 648), (576, 664), (540, 726), (453, 675)],
    [(432, 678), (456, 684), (519, 777), (504, 820)],
    [(605, 602), (619, 642), (590, 748), (511, 873), (504, 820), (545, 712)]]
PANEL = [[[q[i], q[(i + 1) % len(q)]] for i in range(len(q))] for q in CORNERS]
def _edge(e): e = np.array([[(x - 512) * 1.245e-3, (1447 - y) * 1.245e-3] for x, y in e]); return spline(e, 24)[:-1] if len(e) > 2 else e[:1]
POLY = [[np.vstack([_edge(e + [q[(i + 1) % len(q)][0]] if e[-1] != q[(i + 1) % len(q)][0] else e) for i, e in enumerate(q)]), 1] for q in PANEL]
def smooth_poly(q, n=6): c = np.vstack([q, q[:1]]); return c
def pd(p2, q):
    """signed distance to a closed polygon, positive inside"""
    a, b = q, np.roll(q, -1, 0); best = np.full(len(p2), 9.)
    for x, y in zip(a, b): d = y - x; t = np.clip(((p2 - x) @ d) / (d @ d), 0, 1); best = np.minimum(best, np.hypot(*(p2 - x - t[:, None] * d).T))
    return np.where(Poly(q).has(p2), best, -best)
_PG = None
def panel_grid():
    """signed distance to the panels on a half millimetre grid, kept in work/panels.npz"""
    global _PG
    if _PG is None:
        import hashlib; key = hashlib.md5(repr(PANEL).encode()).hexdigest(); f = P / 'work/panels.npz'
        if not f.exists() or str(np.load(f)['key']) != key: X, Z = np.arange(-.15, .15001, 5e-4), np.arange(.70, 1.42, 5e-4); p2 = np.stack(np.meshgrid(X, Z, indexing='ij'), -1).reshape(-1, 2); np.savez(f, key=key, d=np.max([pd(p2, q) for q, _ in POLY], axis=0).reshape(len(X), len(Z)).astype('f4'))
        _PG = np.load(f)['d'].astype(float)
    return _PG
def panels(v, arm):
    """distance field of the black insets on the trunk (positive inside)"""
    p2 = v[:, [0, 2]]; a = np.abs(SK.ang(v)); z = v[:, 2]; band = np.minimum(np.where(z < .955, .0085, .0085 * ss(1.04, .955, z)) - np.abs(a - np.interp(z, [.80, .95, 1.04], [1.30, 1.36, 1.5])) * .155, 1.03 - z); d = map_coordinates(panel_grid(), [(p2[:, 0] + .15) / 5e-4, (p2[:, 1] - .70) / 5e-4], order=1, mode='nearest'); d = d / np.clip(np.abs(BODY.near(v, .1)[4][:, 1]), .22, 1)      # measured along the cloth, also where it turns to the side
    d = np.where(a > 1.25, np.minimum(d, (1.33 - a) * .15), d) * 1.; bk = np.pi - a; d = np.where(a > 1.6, np.maximum(-.012 - 0 * a, .010 - np.abs(np.abs(v[:, 0]) - np.interp(z, [.8, 1.1, 1.35], [.075, .045, .085])) - .02 * (z > 1.36)), d); d = np.where((np.abs(v[:, 0]) < .08) & (v[:, 1] < 0), np.minimum(d, 1.383 - z), d); return np.where(arm > .5, -.05, np.maximum(d, band))      # the panels end under the shoulder piece, none shows in its neckline
def armshare(p):
    """share of the arm at points near the skin, interpolated, so that the armhole seam is a clean line"""
    _, i, _, w, _ = BODY.near(p, .1); return (ba[:, 0][BT[i]] * w).sum(1) * ~((np.abs(p[:, 0]) < .21) & (p[:, 2] < 1.0))
def armof(v): return np.where(v[:, 0] > 0, 1, 0)
def sleeve_lines(x, a, A):
    """distance to the cord lines on the sleeve (metres), and the cuff"""
    r = .040; L = [([(.13, 75), (.20, 40), (.275, 20)], 0), ([(.20, -10), (.205, 40), (.255, 95)], 0), ([(A.Le + .02, 150), (A.Le + .09, 105), (A.Le + .16, 60), (A.Lw - .035, 40)], 0), ([(A.Le + .02, 158), (A.Le + .10, 128), (A.Le + .17, 95), (A.Lw - .035, 80)], 0)]; d = np.full(len(x), 9.)
    for pts, _ in L: c = spline(np.array(pts, float) * [1, PI / 180], 40); q = np.stack([x[:, None] - c[None, :, 0], ((a[:, None] - c[None, :, 1] + PI) % (2 * PI) - PI) * r], -1); i = np.clip(np.hypot(q[..., 0], q[..., 1]).argmin(1), 1, 38); n_ = np.arange(len(x)); e_ = un(np.array([1, r]) * (c[i + 1] - c[i - 1])); w_ = q[n_, i]; t_ = np.clip((w_ * e_).sum(1), -.012, .012); d = np.minimum(d, np.hypot(*(w_ - t_[:, None] * e_).T))
    return d
def fields(v, w):
    """offset (m) and black mask of the fine tunic at points v of the plain skin; w: arm share"""
    n = len(v); off = np.zeros(n); blk = np.zeros(n, bool); d = panels(v, w); cord = lambda d, r=.0021, h=.0019: h * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) - .0007 * np.exp(-((np.abs(d) - r - .0008) / .0009) ** 2)
    off += np.where(w > .5, 0, cord(d) - .0006 * ss(0, .004, d)); blk |= d > -.0022
    for k, sg in (('L', 1), ('R', -1)):
        A = ARM[k]; i = np.flatnonzero((w > .5) & (v[:, 0] * sg > 0)); x, a, _ = A.local(v[i]); a = a * sg; e = A.Le; c = sleeve_lines(x, a, A); off[i] += cord(c, .0018, .0016); blk[i] |= c < .0019; cf = x - (A.Lw - .034); off[i] += .0012 * ss(-.0005, .0005, cf) + cord(cf, .0016, .0012); blk[i] |= cf > -.001
        off[i] += folds(x, a, .042, [(e - .055, 60, e - .02, -70, .006, 6, 3.4), (e - .025, 95, e + .012, -50, -.004, 5.5, 4.0), (e + .008, 80, e + .035, -80, .006, 5.5, 3.4), (e + .045, 40, e + .06, -120, .008, 6.5, 2.6), (e - .09, 130, e - .05, 20, .010, 7, 1.8), (.07, 60, .13, 150, .01, 8, 1.8), (.05, -40, .10, 40, .01, 8, 1.6), (e + .10, -30, e + .13, 100, .006, 6, 1.2)])
    z, x = v[:, 2], v[:, 0]; t = w < .5; fr = v[:, 1] < -.02
    def ridge(x0, z0, x1, z1, wd, h):
        """one drawn fold: a crest with a shallow valley beside it, running out at both ends"""
        e = np.array([x1 - x0, z1 - z0]); s_ = np.clip(((x - x0) * e[0] + (z - z0) * e[1]) / (e @ e), 0, 1); u = ((x - x0 - s_ * e[0]) * -e[1] + (z - z0 - s_ * e[1]) * e[0]) / math.hypot(*e); g = np.hypot(x - x0 - s_ * e[0], z - z0 - s_ * e[1]); return h * (np.exp(-(g / wd) ** 2) - .55 * np.exp(-((u - 1.7 * wd) / wd) ** 2) * (np.abs(g - np.abs(u)) < 1e-6)) * np.sin(PI * np.clip(s_ * .94 + .03, 0, 1)) ** .7
    for q in ((.138, 1.322, .070, 1.268, .0075, .0034), (.140, 1.300, .082, 1.232, .0070, .0036), (.136, 1.275, .092, 1.206, .0065, .0030), (.120, 1.146, .040, 1.092, .0080, .0032), (.112, 1.098, .058, 1.076, .0060, .0024), (.114, 1.046, .036, 1.078, .0075, .0030), (.108, 1.018, .066, 1.036, .0060, .0020), (.045, 1.196, .012, 1.150, .0070, .0022)):
        for sg in (1, -1): k_ = 1 if sg > 0 else .82; off += np.where(t & (v[:, 1] < .03), ridge(q[0] * sg, q[1] - .006 * (sg < 0), q[2] * sg, q[3] + .004 * (sg < 0), q[4], q[5] * k_), 0)
    nk = NECK_Z + (v[:, 1] + .06) * .22 - z; col = t & (z > 1.36) & (np.abs(x) < .09); off += np.where(col, .0016 * ss(.0305, .0295, nk) + cord(nk - .0295, .0016, .0010) + .0010 * np.exp(-((nk - .003) / .003) ** 2), 0); blk |= col & (nk < .030)
    c = col & (v[:, 1] < -.03) & (np.abs(x) < .012) & (nk < .085); off += np.where(c, .0014 * ss(.012, .0105, np.abs(x)), 0); blk |= c
    h = z - hem(SK.ang(v)); sk = t & (z < .93); off += np.where(sk & (np.abs(d) > .004), .0009 * ss(.014, .013, h), 0); return off, blk
def paint(p):
    """preview colour of the tunic at points on it: cloth, black panels, a lighter piping along every seam"""
    w = armshare(p); _, blk = fields(p, w); c = np.where(blk[:, None], BLACK, PURPLE).astype(float); d = np.abs(panels(p, w)); c = c * (1 - .55 * np.exp(-((d - .0032) / .0016) ** 2))[:, None]; c = np.where((d < .0019)[:, None] & (w < .5)[:, None], np.array([.27, .26, .28]), c); return c
def leggings():
    """v, f: the legs from under the skirt into the boots, closed at the crotch"""
    n = vnorm(bv, BT); m = ss(.80, .86, bv[:, 2]) * ss(.97, .93, bv[:, 2]); v = taut(bv + n * .0022, bf, .0020, m, 6, 6); d = np.minimum(np.minimum(.905 - bv[:, 2], bv[:, 2] - .520), np.where(ba[:, 0] > .3, -.05, .05)); return clip(v, BT, d, ba)[:2]
def nail(i, k, long=.0135, tree=None):
    """a pointed nail: bed on the back of the last joint, ridge down the middle, tip beyond the finger"""
    a, b, m = J[f'finger{i}-3.{k}'], JT[f'finger{i}-3.{k}'], J[f'finger{i}-2.{k}']; d = un(b - a); bend = (a - m) - d * ((a - m) @ d); bend = un(bend) if np.linalg.norm(bend) > 1e-4 else un(np.cross(d, [0, 1, 0])); w = J['wrist.' + k]
    if i == 1: c_ = np.cross(d, J[f'finger2-1.{k}'] - J[f'finger1-2.{k}']); bend = un(np.cross(c_, d)); bend = -bend * np.sign(bend @ (J[f'finger2-1.{k}'] - a))
    up = bend; s = np.cross(d, up); L_ = np.linalg.norm(b - a); T_ = tree or NTREE[k]; hw = .0052 if i == 1 else .0040 if i == 5 else .0044; P_ = []
    def top(t, x):
        o = a + d * (t * L_) + s * x + up * .02; h = T_.ray(o[None], -up)[0][0]; return o - up * (h if np.isfinite(h) and h < .03 else .016)
    row = lambda tc, te, hx, hc, he: [top(tc, 0) + up * hc, top(te, -hx) + up * he - s * .0004, top(te, hx) + up * he + s * .0004]
    A_, B_, C_ = row(.54, .63, hw * .72, -.0014, -.0018), row(.62, .70, hw * .84, .0011, .0008), row(.95, .92, hw * .96, .0013, .0007); tip = b + d * (long + .004) - up * .0015; under = (C_[1] + C_[2]) / 2 - up * .0024      # the root dips into the skin, so the edge is one clean curve
    v = np.array(A_ + B_ + C_ + [tip, under]); f = [[0, 1, 4, 3], [0, 3, 5, 2], [3, 4, 7, 6], [3, 6, 8, 5], [6, 7, 9], [6, 9, 8], [7, 10, 9], [10, 8, 9], [1, 7, 4], [1, 10, 7], [2, 5, 8], [2, 8, 10]]; n = np.cross(v[4] - v[3], v[7] - v[3]); return v, f if n @ up > 0 else [x[::-1] for x in f]
_hh = Mesh.load(P / 'work/head.npz').p if (P / 'work/head.npz').exists() else {}; NTREE = {k: Tree(_hh['Hand.' + k][0], tri(np.asarray(_hh['Hand.' + k][1]))) for k in 'LR'} if _hh else {}
if __name__ == '__main__':
    m = Mesh(); v, f = tunic(24)
    from scipy.spatial import cKDTree
    a = ba[cKDTree(bv).query(v)[1]][:, 0]; f_ = [list(q) for q in f]
    def sub(v, f):                                                       # midpoint subdivision
        e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel().reshape(3, -1).T + len(v); v = np.vstack([v, (v[u[:, 0]] + v[u[:, 1]]) / 2]); return v, np.vstack([np.c_[f[:, 0], inv[:, 0], inv[:, 2]], np.c_[f[:, 1], inv[:, 1], inv[:, 0]], np.c_[f[:, 2], inv[:, 2], inv[:, 1]], inv]).astype('i4')
    for _ in range(3): v, f = sub(v, f); v = smooth(v, edges(f), 2, .5, (lambda b: b)(np.where(np.isin(np.arange(len(v)), np.concatenate(border(f))), 0., 1.)))
    a = armshare(v); off, blk = fields(v, a); v = v + vnorm(v, f) * off[:, None]; fb = blk[f].sum(1) >= 2
    m.add('Tunic', *compact(v, f[~fb]), PURPLE); m.add('Tunic.black', *compact(v, f[fb]), BLACK); m.p = {n: (q[0], np.array(q[1], 'i4'), q[2]) for n, q in m.p.items()}
    lv, lf = leggings(); m.add('Leggings', lv, lf, LEG); m.save(P / 'work/suit.npz'); print({n: len(q[1]) for n, q in m.p.items()}, [(len(l), v[l].mean(0).round(3).tolist()) for l in border(f)][:8])
