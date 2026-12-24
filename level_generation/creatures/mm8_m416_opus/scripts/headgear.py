"""Step 1e: bandanna with knot and two tails, the curly hair (one closed hanging mass, closed temple locks in front of the ears) and the gauntlet, detailed. Writes work/headgear.npz. low.py uses the same functions.
Side view numbers from references_hd/03_left.png, 02_back.png and head_front.png."""
from limb import *
import garments as G
TEAL, HAIR, GLOVE = G.TEAL, (.58, .25, .12), (.34, .21, .13); PI = math.pi; gs, wrap_ = G.gs, G.wrap_; H = Mesh.load(P / 'work/head.npz'); hv, hf, _ = H.p['Skin']; hf = tri(np.asarray(hf)); HT = Tree(hv, hf); m = Mesh()
# ------------------------------------------------------------------ bandanna: a radius map round a point inside the skull
C = np.array([0, -.045, 1.612]); AX = (.0735, .0930, .1000, .1045); KN = np.array([0, .0580, 1.606])        # half width, front, back, up; the knot
EDGE = np.array([(-.160, 1.6455), (-.143, 1.6455), (-.107, 1.6400), (-.061, 1.6300), (-.016, 1.6190), (.030, 1.6030), (.047, 1.5965), (.080, 1.5900)])                                      # lower edge, seen from the side: y, z
def dirs(a, b): return np.stack([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)], -1)
def skull(d): r = HT.ray(np.broadcast_to(C, d.shape).reshape(-1, 3), d.reshape(-1, 3), .3)[0].reshape(d.shape[:-1]); return np.where(np.isfinite(r), r, .08)
_a, _b = np.meshgrid(np.linspace(-PI, PI, 180, endpoint=False), np.linspace(-.7, PI / 2, 80), indexing='ij'); _s = skull(dirs(_a, _b)); _ear = (np.abs(np.abs(_a) - 1.75) < .5) & (_b < .05); _s = np.where(_ear, np.minimum(_s, .074), _s); SK = gaussian_filter(_s, (2, 2), mode=('wrap', 'nearest'))
def sk(a, b): return map_coordinates(np.pad(SK, ((0, 1), (0, 0)), mode='wrap'), [((np.asarray(a) + PI) / (2 * PI) * 180) % 180, np.clip((np.asarray(b) + .7) / (PI / 2 + .7) * 79, 0, 79)], order=1, mode='nearest')
def rad(a, b):
    d = dirs(a, b); e = 2.08; y = np.where(d[..., 1] < 0, AX[1], AX[2]); r = (np.abs(d[..., 0] / AX[0]) ** e + np.abs(d[..., 1] / y) ** e + np.abs(d[..., 2] / AX[3]) ** e) ** (-1 / e); s_ = sk(a, b) + .0040; k = .004; h = np.clip(.5 + .5 * (r - s_) / k, 0, 1); return s_ * (1 - h) + r * h + k * h * (1 - h)
def edge_b(a):
    """elevation of the lower edge at each azimuth"""
    b = np.linspace(-.6, .9, 240); A, B = np.meshgrid(np.atleast_1d(a), b, indexing='ij'); p = C + dirs(A, B) * rad(A, B)[..., None]; ok = p[..., 2] > np.interp(p[..., 1], *EDGE.T); i = ok.shape[1] - np.argmax(~ok[:, ::-1], 1); i = np.clip(i, 1, 239); f1 = (p[..., 2] - np.interp(p[..., 1], *EDGE.T)); r = np.arange(len(i)); t = f1[r, i - 1] / (f1[r, i - 1] - f1[r, i] + 1e-12); return b[i - 1] + (b[i] - b[i - 1]) * np.clip(t, 0, 1)
_ea = np.linspace(-PI, PI, 361); _eb = gaussian_filter(edge_b(_ea), 3, mode='wrap')
def eb(a): return np.interp(wrap_(np.asarray(a)), _ea, _eb)
KD = un(KN - C)
_kx = np.array([1., 0, 0]); _ky = np.cross(_kx, KD)
rng = np.random.default_rng(8)
RAYS = [(t_, w_, h_, l_) for t_, w_, h_, l_ in ((-.20, .10, 4.4, 1.5), (.02, .085, 3.4, 2.1), (.24, .10, 4.0, 1.6), (.52, .13, 3.6, 1.35), (.88, .15, 4.0, 1.1), (1.25, .15, 3.6, .9), (1.62, .16, 3.0, .7), (-2.94, .10, 4.4, 1.5), (3.12, .085, 3.4, 2.1), (2.90, .10, 4.0, 1.6), (2.62, .13, 3.6, 1.35), (2.26, .15, 4.0, 1.1), (1.90, .15, 3.6, .9), (.10, .075, 3.2, 2.7), (.36, .085, 3.4, 2.6), (.68, .10, 3.2, 2.2), (3.04, .075, 3.2, 2.7), (2.76, .085, 3.4, 2.5), (2.44, .10, 3.2, 2.1))]
def wind(d, coarse=False):
    """folds of the cloth: ridges that run from the knot round the head and die out"""
    rho = np.arccos(np.clip(d @ KD, -1, 1)); th = np.arctan2(d @ _ky, d @ _kx); o = 0 * rho
    for t_, w_, h_, l_ in RAYS: q = wrap_(th - t_ - .10 * np.sin(rho * 2.2 + t_ * 3)) / (w_ * (.75 + .30 * rho)); o = o + h_ * 1e-3 * ss(.10, .22, rho) * ss(l_ * 1.25 + .55, l_ * 1.1 - .35, rho) * (np.exp(-q * q) - .45 * np.exp(-(np.abs(q) - 1.75) ** 2 * 1.4))
    return o * (1.25 + .55 * ss(1.9, .6, rho)) * (.95 if coarse else 1)
def band(a, t, relief=True, off=0.):
    """t 0 lower edge .. 1 crown"""
    b = eb(a) + (PI / 2 - .001 - eb(a)) * t; d = dirs(a, b); r = rad(a, b); L_ = (b - eb(a)) * r; tm = ss(.75, 1.05, np.abs(wrap_(np.asarray(a)))); hg = sk(a, b) + .0046 + .0020 * tm + .0040 * ss(0, .050, L_); r = r + np.minimum(hg - r, 0) * ss(.070, .012, L_); o = wind(d, not relief) * ss(.001, .020, L_) + off; o = np.maximum(r + o, sk(a, b) + .0036 + .0020 * tm) - r; p = C + d * (r + o)[..., None]
    if relief: p = p + d * (-.0014 * ss(.010, 0, L_) + .0004 * gs(L_ - .0045, .004) - .0008 * gs(L_ - .0098, .0010) + G.cloth(p.reshape(-1, 3), .0016, (45, 45, 45), 13).reshape(r.shape))[..., None]
    return p
def under(a, dz, off):
    """points behind the edge, on the head"""
    b = eb(a) + dz; return C + dirs(a, b) * (sk(a, b) + off)[..., None]
def knot(A, B): d = np.stack([np.cos(B) * np.cos(A), np.sin(B), np.cos(B) * np.sin(A)], -1); r = 1 + .09 * np.sin(5 * d[..., 2] + 4 * d[..., 0]) - .10 * gs(d[..., 0] - .45 * d[..., 2], .16); return KN + [0, .004, -.001] + d * [.0165, .0135, .0195] * r[..., None]
def leaf(sx, nt=80, nw=28, relief=True):
    """one tail of the bandanna: a pointed leaf of cloth that hangs from the knot, away from the hair. -> outer points"""
    c = spline(np.array([(sx * .006, .066, 1.601), (sx * .013, .083, 1.586), (sx * .019, .099, 1.562), (sx * .024, .110, 1.533), (sx * .027, .117, 1.500)] if sx > 0 else [(-.006, .066, 1.600), (-.012, .084, 1.584), (-.016, .100, 1.561), (-.018, .110, 1.536), (-.017, .117, 1.510)]), nt); t = np.linspace(0, 1, nt); w = np.interp(t, [0, .12, .35, .55, .75, .9, 1], [.0055, .0085, .0165, .0195, .0155, .0075, .0008]); T_ = un(np.gradient(c, axis=0)); x = un(np.array([1., 0, 0]) - T_ * T_[:, :1]); n = np.cross(x, T_); n = n * np.sign(n[:, 1:2]); s = np.linspace(-1, 1, nw); h = (.0060 * (1 - s[None] ** 2) + .0022 * np.sin(5 * s[None] + 2.5 * t[:, None] * sx) * (1 if relief else .6)) * (w / .0195)[:, None]; return c[:, None] + (w[:, None] * s)[..., None] * x[:, None] + h[..., None] * n[:, None]
# ------------------------------------------------------------------ hair: hanging mass. u -1 (front edge behind her right ear) .. 1; it comes out from under the bandanna everywhere and starts right behind the ear
SEC = np.array([  # z, half width, back y, front edge y, y of the widest place
    (1.640, .0640, .0390, -.0190, -.0450), (1.600, .0690, .0465, -.0190, -.0420), (1.570, .0800, .0620, -.0185, -.0360), (1.545, .0885, .0730, -.0170, -.0310), (1.510, .0950, .0790, -.0140, -.0270), (1.480, .1000, .0845, -.0060, -.0190),
    (1.455, .1030, .0885, .0050, -.0070), (1.425, .1000, .0920, .0220, .0120), (1.390, .0830, .0945, .0460, .0380), (1.350, .0580, .0940, .0640, .0600)])
def cross(u, z):
    """middle surface of the hair: horizontal section, half an ellipse open to the front"""
    w, yb, yf, y0 = (np.interp(z, SEC[::-1, 0], SEC[::-1, k]) for k in (1, 2, 3, 4)); a = np.abs(u); e = 1 - .18 * ss(1.59, 1.52, z); th = a * np.arccos(np.clip((yf - y0) / (yb - y0), 0, 1) ** (1 / e)); x = w * np.sin(th) ** e; y = y0 + (yb - y0) * np.maximum(np.cos(th), 0) ** e; return np.stack([x * np.sign(u), y, z], -1)
def _top():
    u = np.linspace(-1.06, 1.06, 213); z = 0 * u + 1.62
    for _ in range(12): z = .5 * z + .5 * (np.interp(cross(u, z)[:, 1], *EDGE.T) + .019)
    return u, z
_tu, _tz = _top()
def ztop(u): return np.interp(u, _tu, _tz)                      # the roots: 19 mm under the edge of the cloth
ROOT = .0028                                                  # over the skin: above it, below the cloth
def mid(u, z):
    """middle surface; at the roots it lies on the skull"""
    p = cross(u, z); L_ = ztop(u) - z; d = p - C; r = np.linalg.norm(d, axis=-1); d = d / r[..., None]; a = np.arctan2(d[..., 0], -d[..., 1]); b = np.arcsin(np.clip(d[..., 2], -1, 1)); s_ = sk(a, b) + ROOT; k = ss(.010, .066, L_); r2 = s_ * (1 - k) + np.maximum(r, s_ * ss(.110, .080, L_)) * k; return C + d * r2[..., None]
def mid_n(u, z): t = un(mid(u + .01, z) - mid(u - .01, z)); return t, un(np.cross(np.array([0, 0, 1.]), t))
# wavy masses: middle and half width in u, heights of the two or three points, phase, layer (outward), wave length
LOCKS = {'M': (.04, .33, (1.374, 1.350, 1.386), .4, .0060, .082), 'ML': (.47, .30, (1.392, 1.414), 2.3, .0005, .074), 'MR': (-.42, .31, (1.372, 1.404), 4.3, .0012, .088), 'L': (.82, .25, (1.418, 1.444), 5.3, .0060, .070), 'R': (-.80, .26, (1.438, 1.412), 1.2, .0058, .078)}
def tips(k, s):
    """lower contour of one mass: full round points with shallow clefts"""
    T_ = LOCKS[k][2]; n = len(T_); q = (np.asarray(s, float) + 1) / 2 * n; i = np.clip(np.floor(q), 0, n - 1).astype(int); f = np.abs(q - i - .5) * 2; T_ = np.array(T_); side = np.where(q > i + .5, np.minimum(i + 1, n - 1), np.maximum(i - 1, 0)); v = np.where((q < .5) | (q > n - .5), T_[i] + .034, np.maximum(T_[i], T_[side]) + .020); return T_[i] + (v - T_[i]) * f ** 1.7, q, i
def lock(k, s, t, relief=1.):
    """one mass, s -1..1 across, t 0 under the bandanna .. 1 tips; the whole sways sideways and in and out. -> outer face, inner face"""
    u0, hw, T_, ph, lay, wl = LOCKS[k]; s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); zt, q, i = tips(k, s); u = np.clip(u0 + hw * (1 - .10 * ss(.55, 1, t)) * s, -1.03, 1.03); z0 = ztop(u); z = z0 + (zt - z0) * t; L_ = z0 - z; amp = ss(.016, .070, L_); ridge = np.cos(PI * np.clip(q - i - .5, -.5, .5)) ** .8; arg = 2 * PI * L_ / wl + ph; tn, n = mid_n(u, z); p = mid(u, z)
    side = amp * (.0095 * np.sin(arg + .35 * s) + .0016 * np.sin(arg * 1.7 + 2.1 * i)); rad_ = amp * .0050 * np.cos(arg + .35 * s + .5); tp = .30 + .70 * np.sqrt(np.clip((1 - t) / .16, 0, 1)); lens = np.sqrt(np.clip(1 - s * s, 0, 1)); h = amp * tp * (.0050 * lens + .0045 * (ridge - .5)) + .0022 * ss(.008, .060, L_) * tp; fine = 0
    if relief: r_ = ss(.004, .030, L_); fine = tp * (.0013 * amp * np.sin(q * 2 * PI * 4 + 2.5 * np.sin(arg)) + (.0002 + .0005 * r_) * np.sin(q * 2 * PI * 9 + 3 * np.sin(arg * 1.3)))
    m_ = p + tn * side[..., None] + n * (lay * ss(.020, .068, L_) + rad_)[..., None]; back = (.0030 + .0050 * lens) * tp; return m_ + n * (h + fine)[..., None], m_ - n * back[..., None]
def base(u, t):
    """short smooth mass behind the locks, so that no gap shows the neck. -> outer, inner face"""
    z0 = ztop(u); z = z0 + (np.interp(np.abs(u), [0, .4, .8, 1.], [1.400, 1.415, 1.448, 1.470]) - z0) * t; n = mid_n(u, z)[1]; p = mid(u, z); d = ss(.014, .05, z0 - z); return p - n * (.0004 + .0036 * d)[..., None], p - n * (.0055 + .0085 * d * ss(1.02, .7, t))[..., None]
def envelope():
    """the outer face of all masses together as heights over the middle surface, on u x z; the lower contour and the wavy front edges"""
    ug, zg = np.linspace(-1.06, 1.06, 213), np.linspace(1.33, 1.65, 161); U, Z = np.meshgrid(ug, zg, indexing='ij'); Mv = mid(U, Z).reshape(-1, 3); Mn = mid_n(U, Z)[1].reshape(-1, 3); from scipy.spatial import cKDTree; K = cKDTree(Mv); E = np.full(U.shape, -1.); s, t = np.meshgrid(np.linspace(-1, 1, 260), np.linspace(0, 1, 420))
    for k in LOCKS: o = lock(k, s, t, 0.)[0].reshape(-1, 3); _, i = K.query(o); h = ((o - Mv[i]) * Mn[i]).sum(1); np.maximum.at(E.reshape(-1), i, h)
    return ug, zg, E
def game_hair(cols=171, rows=100):
    """one dense clean sheet round the masses: outer face, points, lining; no opening inside. low.py reduces it. -> v, f, share of the lining"""
    ug, zg, E = envelope(); occ = E > -.5; occ = gaussian_filter(occ.astype(float), 1.) > .45; w = occ.astype(float); g = lambda q: gaussian_filter(q, (3.0, 1.6)); H_ = g(np.where(E > -.5, E, 0) * (E > -.5)) / np.maximum(g((E > -.5).astype(float)), 1e-3)
    bot = np.array([zg[np.argmax(x)] if x.any() else np.nan for x in occ]); hi = np.array([np.interp(z, zg, [ug[np.nonzero(c)[0].max()] if c.any() else np.nan for c in occ.T]) for z in zg]); lo = np.array([ug[np.nonzero(c)[0].min()] if c.any() else np.nan for c in occ.T]); ok = np.isfinite(hi); hi, lo = np.interp(zg, zg[ok], hi[ok]), np.interp(zg, zg[ok], lo[ok]); hi, lo = gaussian_filter(np.minimum(hi, 1.05), 2.4), gaussian_filter(np.maximum(lo, -1.05), 2.4)
    ok = np.isfinite(bot); bot = gaussian_filter(np.interp(ug, ug[ok], bot[ok]), 1.2)
    c = np.linspace(-1, 1, cols); from scipy.interpolate import RegularGridInterpolator as RG; Hq = RG((ug, zg), H_, bounds_error=False, fill_value=None)
    def at(c_, t):
        u = c_.copy(); z = 0 * u
        for _ in range(24):
            z = ztop(u) + (np.interp(u, ug, bot) - ztop(u)) * t; k = ss(.45, 1., np.abs(c_)); e_ = np.where(c_ > 0, np.interp(z, zg, hi), -np.interp(z, zg, lo)); u = .5 * u + .5 * c_ * (1 + (np.minimum(e_, 1.05) - 1) * k)
        return u, z
    T_ = np.concatenate([[0, .07], np.linspace(.17, .90, rows - 2), [1.]]); out, inn = [], []
    for t in T_: u, z = at(c, t); n = mid_n(u, z)[1]; h = np.where(t > .06, Hq(np.c_[u, z]), .0002); h = h * np.sqrt(np.clip((1.02 - t) / .06, 0, 1)); out.append(mid(u, z) + n * h[:, None])
    for t in np.linspace(.10, .97, 30): u, z = at(c, t); n = mid_n(u, z)[1]; L_ = ztop(u) - z; h = -.0065 * ss(.014, .05, L_) * np.sqrt(np.clip((1.02 - t) / .10, 0, 1)) - .0012; inn.append(mid(u, z) + n * h[:, None])
    n = cols; v = np.vstack(out + inn); f = []; R_, S_ = len(out), len(inn)
    for j in range(R_ - 1): f += [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for i in range(n - 1)]
    b0 = R_ * n
    for j in range(S_ - 1): f += [[b0 + j * n + i, b0 + (j + 1) * n + i, b0 + (j + 1) * n + i + 1, b0 + j * n + i + 1] for i in range(n - 1)]
    a_, b_ = (R_ - 1) * n, b0 + (S_ - 1) * n; f += [[a_ + i, a_ + i + 1, b_ + i + 1, b_ + i] for i in range(n - 1)]
    for i, fl in ((0, 1), (n - 1, 0)):                         # the front edges, outer and inner column joined
        A = [j * n + i for j in range(R_)]; B_ = [b0 + j * n + i for j in range(S_)] + [a_ + i]; j = k = 0; dz = lambda x: v[x][2]
        while j < len(A) - 1 or k < len(B_) - 1:
            if k == len(B_) - 1 or (j < len(A) - 1 and dz(A[j + 1]) >= dz(B_[k + 1])): q = [A[j], A[j + 1], B_[k]]; j += 1
            else: q = [A[j], B_[k + 1], B_[k]]; k += 1
            if len(set(q)) == 3: f.append(q if fl else q[::-1])
    return v, f, np.arange(len(v)) >= b0, np.repeat(np.r_[T_, np.ones(S_)], n)
def _strand_path(sx, n=120):
    """a loose lock that starts under the cloth, swings in soft waves and ends in a point; its line and the skin's normals are smoothed, or it knots where the skin bends"""
    c = np.array([(.0700, -.0600, 1.627), (.0725, -.0595, 1.606), (.0735, -.0575, 1.585), (.0735, -.0580, 1.563), (.0715, -.0605, 1.540), (.0690, -.0605, 1.520), (.0670, -.0580, 1.500)]) if sx > 0 else np.array([(.0700, -.0610, 1.627), (.0725, -.0595, 1.608), (.0735, -.0575, 1.589), (.0735, -.0580, 1.570), (.0720, -.0605, 1.552), (.0700, -.0600, 1.536), (.0685, -.0575, 1.522)])
    from scipy.ndimage import gaussian_filter1d as g1; c = spline(c, n); u = np.linspace(0, 1, n); _, _, q, _, nn = HT.near(c); nn = un(g1(un(nn), 9, axis=0, mode='nearest')); q = g1(q, 5, axis=0, mode='nearest'); T_ = un(np.gradient(c, axis=0)); W_ = un(np.cross(nn, T_)); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; ph = .4 if sx > 0 else 2.0
    c = q + W_ * (.0032 * np.sin(2 * PI * L_ / .046 + ph) * ss(.10, .40, u))[:, None] + nn * (np.interp(u, [0, .2, .6, 1], [.0004, .0024, .0044, .0050]) + .0012 * np.sin(2 * PI * L_ / .046 + ph + 1.4) * ss(.15, .5, u))[:, None]; T_ = un(np.gradient(c, axis=0)); return c, nn, un(np.cross(nn, T_)), u
STR = {sx: _strand_path(sx) for sx in (1, -1)}
def strand(sx, s, t, relief=1.):
    """a loose wavy lock in front of the ear, from under the bandanna to the jaw; s 0..1 round, t 0..1 down"""
    c, n, W_, u = STR[sx]; at = lambda a: np.stack([np.interp(t, u, a[:, k]) for k in range(3)], -1); w = np.interp(t, [0, .15, .45, .75, .92, 1], [.0060, .0074, .0062, .0040, .0018, .0003]); h = np.interp(t, [0, .2, .6, .9, 1], [.0016, .0030, .0028, .0012, .0002]); a_ = 2 * PI * s; y = np.sin(a_); x = np.cos(a_); o = at(c) + at(W_) * (w * x)[..., None] * sx + at(n) * (h * np.sign(y) * np.abs(y) ** .8)[..., None]
    return o + at(n) * (relief * h * .16 * (np.sin(x * 2.4 * PI + 1.6 * np.sin(t * 7)) + .5 * np.sin(x * 5.3 * PI + 2 * np.sin(t * 9))) * ss(0, .5, y))[..., None]
def shell(o, i):
    """closes two faces of the same grid along their border"""
    v1, f1 = grid(o, close_u=False); v2, f2 = grid(i, close_u=False); rim = lambda g: np.concatenate([g[0], g[1:, -1], g[-1, ::-1][1:], g[::-1, 0][1:-1]]); v3, f3 = grid(np.stack([rim(o), rim(i)])); n1, n2 = len(v1), len(v1) + len(v2); return np.vstack([v1, v2, v3]), f1 + [[x + n1 for x in g[::-1]] for g in f2] + [[x + n2 for x in g[::-1]] for g in f3]
# temple locks in front of the ears: region of the head seen from the side (y, z)
TEMP = np.array([(-.080, 1.660), (-.084, 1.636), (-.0745, 1.6165), (-.0760, 1.6060), (-.0660, 1.5930), (-.0668, 1.5800), (-.0575, 1.5640), (-.0530, 1.5720), (-.0520, 1.5820), (-.0480, 1.598), (-.0400, 1.607), (-.0260, 1.612), (-.0120, 1.611), (-.0040, 1.606), (.0020, 1.602), (.0020, 1.660)])
def temple_field(p): return np.where(np.abs(p[:, 0]) > .030, np.abs(poly_dist(p[:, 1], p[:, 2], np.vstack([TEMP, TEMP[:1]]))) * np.where(Poly(TEMP).has(p[:, 1:]), 1, -1), -.05)
def temple_off(p, d, relief=True):
    o = .0044 * ss(-.0005, .018, d) - .0010 * ss(.002, -.001, d); s = (p[:, 1] + .25 * (p[:, 2] - 1.6)) ; w = .0014 * np.sin(s * 520 + 2.6 * np.sin(p[:, 2] * 150)) + .0009 * np.sin(s * 1100 + 3 * np.sin(p[:, 2] * 210)); o = o + (w if relief else 0) * ss(0, .006, d); q_ = p - C; r_ = np.linalg.norm(q_, axis=1); up = (np.arcsin(np.clip(q_[:, 2] / r_, -1, 1)) - eb(np.arctan2(q_[:, 0], -q_[:, 1]))) * r_; top = .0024 + .0040 * ss(-.003, -.016, up); top = np.minimum(top, .0018 + .0046 * ss(-.012, -.024, p[:, 1])); return np.clip(o, np.where(d > .0012, .0007, -.0012), top)
def temple(relief=True):
    q_ = hv - C; a_ = np.arctan2(q_[:, 0], -q_[:, 1]); d = np.minimum(temple_field(hv), .008 - (np.arcsin(np.clip(q_[:, 2] / np.linalg.norm(q_, axis=1), -1, 1)) - eb(a_)) * np.linalg.norm(q_, axis=1)); k = (hv[:, 2] > 1.52) & (hv[:, 2] < 1.67); f = hf[k[hf].all(1)]; v, f, n = clip(hv, f, d, vnorm(hv, hf)); o = {}
    for k_, sx in (('L', 1), ('R', -1)): v2, f2, n2 = G.biggest(v, f[v[f][:, :, 0].mean(1) * sx > .03], un(n)); d2 = temple_field(v2); o[k_] = (v2 + un(n2) * temple_off(v2, d2, relief)[:, None], f2, v2, n2)
    return o
# ------------------------------------------------------------------ gauntlet on her left forearm and hand
def arm_limb(k):
    sh, el, wr, kn = (J_[x + '.' + k] for x in ('upperarm01', 'lowerarm01', 'wrist', 'finger3-1')); v, f, _ = H.p['Arm.' + k]; A = Limb([el - un(el - sh) * .05, el, el + (wr - el) * .5, wr, wr + (kn - wr) * .5], [0, -1, 0], Tree(v, tri(np.asarray(f))), rmax=.066, blur=(3, 3)); A.sx = 1 if k == 'L' else -1; A.Le = .05; A.Lw = .05 + np.linalg.norm(wr - el); return A
J_ = G.J; GA = arm_limb('L'); GX0 = GA.Le + .052              # the cuff ends below the elbow
def cuff_r(x, a, relief=True):
    r = GA.R(x, a); t = (x - GX0) / (GA.Lw - GX0); base = np.interp(t, [0, .3, .6, .85, 1.0, 1.15], [.0125, .0090, .0062, .0040, .0032, .0024]); r = r * (1 - ss(.55, 0, t) * .55) + r.mean(axis=-1, keepdims=True) * ss(.55, 0, t) * .55 if np.ndim(r) == 2 else r; o = r + base
    if relief: o = o + folds(x, a % (2 * PI), .034, [(GA.Lw - .045, 20, GA.Lw - .038, 200, .005, 6, 1.8), (GA.Lw - .062, 190, GA.Lw - .055, 350, -.005, 7, 1.7), (GA.Lw - .10, 60, GA.Lw - .085, 190, .008, 9, 1.4), (GA.Lw - .12, 220, GA.Lw - .10, 340, -.008, 9, 1.4)]) + .0012 * gs(x - GX0 - .006, .0045) - .0010 * gs(x - GX0 - .0125, .0011); sm = wrap_(a - 2.6) * .036; o = o - (.0011 * gs(sm, .0011) - .0005 * gs(sm - .0035, .0016)) * ss(GX0 + .012, GX0 + .016, x)
    return o
WS = (GA.Lw - .022, GA.Lw - .008)                             # wrist strap
def glove_skin(relief=True):
    """the hand part: her hand, 1.6 mm thicker, nails and knuckle hollows smoothed"""
    v, f, _ = H.p['Arm.L']; f = np.asarray(f); x, a, r = GA.local(v); e = edges(f); q = smooth(v, e, 14, .5, ss(GA.Lw - .02, GA.Lw + .01, x)); n = vnorm(q, tri(f)); q = q + n * .0021; v2, f2 = clip(q, tri(f), x - (GA.Lw - .034) + 9 * (np.linalg.norm(v - J_['finger3-1.L'], axis=1) < .11) * 0); return G.biggest(v2, np.asarray(f2))
if __name__ == '__main__':
    a = np.linspace(-PI, PI, 360, endpoint=False); t = np.linspace(0, .985, 170); A, T_ = np.meshgrid(a, t); p = band(A, T_); lo = [under(a, .20, -.004), under(a, .06, .0002), band(a, 0 * a, False, -.0036), band(a, 0 * a - .004, False, -.0008)]; v, f = grid(np.concatenate([np.array(lo), p]), cap1=True); m.add('Bandanna', v, outward(v, f), TEAL)
    a = np.linspace(0, 2 * PI, 60, endpoint=False); b = np.linspace(-PI / 2 + .05, PI / 2 - .05, 32); A, B = np.meshgrid(a, b); v, f = grid(knot(A, B), cap0=True, cap1=True); m.add('ScarfKnot', v, outward(v, f), TEAL)
    G.m = m
    for sx, k in ((1, 'L'), (-1, 'R')): G.slab('ScarfTail.' + k, leaf(sx), .0022, TEAL, flip=True)
    S_, T_ = np.meshgrid(np.linspace(-1, 1, 201), np.linspace(0, 1, 200))
    for k in LOCKS: v, f = shell(*lock(k, S_, T_)); m.add('Hair.' + k, v, outward(v, f), HAIR)
    v, f = shell(*base(*np.meshgrid(np.linspace(-.96, .96, 190), np.linspace(0, 1, 60)))); m.add('Hair.base', v, outward(v, f), HAIR)
    S_, T_ = np.meshgrid(np.linspace(0, 1, 48, endpoint=False), np.linspace(0, 1, 120))
    for sx, k in ((1, 'L'), (-1, 'R')): v, f = grid(strand(sx, S_, T_), cap0=True, cap1=True); m.add('Strand.' + k, v, outward(v, f), HAIR)
    for k, (v, f, *_x) in temple().items(): m.add('Temple.' + k, v, f, HAIR)
    x = np.linspace(GX0, GA.Lw - .012, 150); a = np.linspace(0, 2 * PI, 180, endpoint=False); X, A = np.meshgrid(x, a, indexing='ij'); p = GA.point(X, A, cuff_r(X, A)); xi = np.array([GX0 + .05, GX0 + .012, GX0 + .0005, GX0 - .0012]); X2, A2 = np.meshgrid(xi, a, indexing='ij'); q = GA.point(X2, A2, cuff_r(np.maximum(X2, GX0), A2, False) + np.array([-.0085, -.0036, -.0032, -.0014])[:, None]); v, f = grid(np.concatenate([q, p])); m.add('GloveCuff', v, outward(v, f), GLOVE)
    x = np.array([WS[0] - .0004, WS[0], WS[0] + .002, WS[1] - .002, WS[1], WS[1] + .0004]); X, A = np.meshgrid(x, a, indexing='ij'); v, f = grid(GA.point(X, A, cuff_r(np.minimum(X, GA.Lw), A, False) + np.array([-.001, .0022, .0030, .0030, .0022, -.001])[:, None])); m.add('GloveStrap', v, outward(v, f), GLOVE)
    v, f = glove_skin(); m.add('Glove', v, f, GLOVE); m.save(P / 'work/headgear.npz'); print({n: len(x[1]) for n, x in m.p.items()})
