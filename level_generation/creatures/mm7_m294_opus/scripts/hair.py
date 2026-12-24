"""Step 1f: long white hair with a middle parting: a cap on the skull, below it nine overlapping locks that part and end in points over the cape; two thin locks each side at the face; the headband with its jewel.
Writes work/hair.npz; low.py uses the same functions."""
from suit import *
import cape as CP
HAIR, GOLD, STONE, STRAP = (.86, .85, .87), (.80, .58, .24), (.90, .92, .95), (.15, .145, .155)
S_ = json.loads((P / 'scripts/face.json').read_text()); K_, Z0 = S_['k'], S_['z0']; PZ = lambda py: Z0 - (np.asarray(py, float) - 556) * K_
_h = Mesh.load(P / 'work/head.npz').p['Skin']; HT = Tree(_h[0], tri(np.asarray(_h[1]))); C = np.array([0, -.052, 1.622]); LOT = None
_a = np.linspace(0, 2 * PI, 180, endpoint=False); _e = np.linspace(-.25, PI / 2, 60); _e[-1] -= .01; _A, _E = np.meshgrid(_a, _e, indexing='ij'); _d = np.stack([np.sin(_A) * np.cos(_E), -np.cos(_A) * np.cos(_E), np.sin(_E)], -1); _r = HT.ray(np.broadcast_to(C, _d.shape).reshape(-1, 3), _d.reshape(-1, 3), .3)[0].reshape(_A.shape); _r = gaussian_filter(np.where(np.isfinite(_r), _r, .09), (3, 2), mode=('wrap', 'nearest'))
def skull(a, e): return map_coordinates(np.pad(_r, ((0, 1), (0, 0)), mode='wrap'), [(np.asarray(a) % (2 * PI)) / (2 * PI) * 180, np.clip((np.asarray(e) + .25) / (PI / 2 + .25) * 59, 0, 59)], order=1, mode='nearest')
def vol(a, e):
    """thickness of the hair on the skull: pressed flat under the band, two full halves above it, a clear parting from the forehead over the crown"""
    b = np.abs(wrapa(a)); up = ss(-.05, .75, e); full = .0140 + .0105 * np.sin(np.clip(e, 0, PI / 2)) ** 2 + .003 * (1 - np.cos(a)) / 2 + .0015 * np.abs(np.sin(a)); part = .0170 * np.exp(-(b / .19) ** 2) * ss(.05, .30, e) * ss(PI / 2, 1.35, e) + .0045 * ss(1.25, PI / 2, e)
    return (.0045 + .0015 * np.sin(b) ** 2) * (1 - up) + full * up - part * up
wrapa = lambda a: (np.asarray(a) + PI) % (2 * PI) - PI
# front edge of the hair: height -> x, y (she looks to -y)
_pp = np.array([312, 345, 385, 430, 480, 540, 600, 660]); _py = np.interp(_pp, [290, 413, 526, 697], [-.110, -.090, -.071, -.061]); _ez, _ex, _ey = [], [], []
for p_, y_ in zip(_pp, _py):
    z_ = float(PZ(p_)); t_ = HT.ray(np.array([[.2, y_, z_]]), [-1, 0, 0])[0][0]; _ez.append(z_); _ex.append((.2 - t_ if np.isfinite(t_) else .03) + .0045); _ey.append(y_)
_ex = list(gaussian_filter(np.array(_ex), .8, mode='nearest'))
for i_, x_ in ((0, .0365), (1, .0415), (2, .0480), (3, .0535)):          # at the forehead and the temple the hair lies on the face as on the front master
    t_ = HT.ray(np.array([[x_, -.5, _ez[i_]]]), [0, 1, 0])[0][0]; _ex[i_] = x_; _ey[i_] = -.5 + t_ - .004
_ey = list(gaussian_filter(np.array(_ey), .8, mode='nearest'))
for z_, x_, y_ in ((1.500, .0665, -.056), (1.475, .0745, -.040), (1.452, .085, -.012), (1.430, .095, .022), (1.400, .105, .060), (1.350, .114, .090), (1.25, .113, .11), (1.10, .103, .13), (.95, .080, .15), (.85, .062, .16)): _ez.append(z_); _ex.append(x_); _ey.append(y_)
_ez, _ex, _ey = (np.array(q)[::-1] for q in (_ez, _ex, _ey)); print('edge', np.c_[_ez, _ex, _ey].round(3).tolist())
def edge_(z): return np.interp(z, _ez, _ex), np.interp(z, _ez, _ey)
WZ, WW = [.85, .95, 1.10, 1.25, 1.35, 1.42, 1.48, 1.54, 1.585, 1.622], [.060, .080, .106, .119, .124, .118, .105, .0915, .0825, .0760]
# what the hair lies on behind: shoulder piece and cape
_xz = None
def backy(x, z):
    """back of the clothes at x, z"""
    global _xz
    if _xz is None:
        X = np.arange(-.2, .2001, .01); Zs = np.arange(.80, 1.48, .01); G = np.zeros((len(X), len(Zs))); V, F, o = [], [], 0
        a = np.linspace(.0, 2 * PI, 160); t = np.linspace(0, 1, 40); v, f = grid(CP.capelet(a, t), close_u=False); V.append(v); F.append(tri(f)); o = len(v)
        for i in range(CP.N): v, f = grid(CP.strip(i, np.linspace(-1, 1, 9)[None], np.linspace(CP.TOPZ_, .75, 40)[:, None], .0022), close_u=False); V.append(v); F.append(tri(f) + o); o += len(v)
        T = Tree(np.vstack(V), np.vstack(F)); XX, ZZ = np.meshgrid(X, Zs, indexing='ij'); t = T.ray(np.stack([XX, 0 * XX + .6, ZZ], -1).reshape(-1, 3), [0, -1, 0])[0].reshape(XX.shape); G = np.where(np.isfinite(t), .6 - t, -.02); G = np.maximum(gaussian_filter(G, (2.2, 2.5), mode='nearest'), G - .004)
        for i in range(len(Zs) - 2, -1, -1): G[:, i] = np.maximum(G[:, i], G[:, i + 1] - .0006)      # hair that hangs over an edge falls straight
        G = np.maximum(gaussian_filter(G, (1.5, 3), mode='nearest'), G - .003); _xz = X, Zs, G
    X, Zs, G = _xz; return map_coordinates(G, [(np.asarray(x) + .2) / .01, (np.asarray(z) - .80) / .01], order=1, mode='nearest')
def surf(q, z):
    """hair surface under the headband: q -1..1 (0 = middle of the back, +-1 = the edges at the face), height z"""
    q, z = np.broadcast_arrays(np.asarray(q, float), np.asarray(z, float)); u = np.abs(q); k = np.sign(q) + (q == 0); xe, ye = edge_(z); wm = np.maximum(np.interp(z, WZ, WW), xe)
    yb = np.maximum(np.interp(z, [.85, 1.1, 1.30, 1.40, 1.46, 1.52, 1.58, 1.622], [.0, .0, .092, .090, .084, .077, .070, .056]), np.where(z < 1.46, backy(0 * z, z) + .017, -9)); t = 1 - u; bg = ss(1.38, 1.47, z); xe = xe * bg + np.maximum(xe, wm) * (1 - bg); P1 = np.stack([xe + ((wm - xe) * 1.9 + .012) * bg - .012 * (1 - bg), ye + .42 * (yb - ye)], -1); P0 = np.stack([xe, ye], -1); P2 = np.stack([.62 * wm, yb], -1); P3 = np.stack([0 * z, yb], -1); t = t[..., None]
    b = P0 * (1 - t) ** 3 + 3 * P1 * t * (1 - t) ** 2 + 3 * P2 * t * t * (1 - t) + P3 * t ** 3; p = np.stack([b[..., 0] * k, b[..., 1], z], -1)
    a = k * (AE + (PI - AE) * (1 - u)); r = skull(a, 0 * a) + vol(a, 0 * a); c = np.stack([C[0] + np.sin(a) * r, C[1] - np.cos(a) * r, z], -1); w = ss(1.530, 1.626, z)[..., None]; p = p * (1 - w) + c * w      # leaves the band flush and swells slowly
    lo = z < 1.44; by = backy(p[..., 0], z) + .016; p[..., 1] = np.where(lo, np.maximum(p[..., 1], by), p[..., 1]); return p
AE = math.atan2(edge_(1.622)[0], -(edge_(1.622)[1] - C[1]))
def cap(q, e):
    """hair on the skull above the headband"""
    q, e = np.broadcast_arrays(np.asarray(q, float), np.asarray(e, float)); k = np.sign(q) + (q == 0); ae = AE * ss(.22, 0, e); a = k * (ae + (PI - ae) * (1 - np.abs(q))); r = skull(a, e) + vol(a, e); return np.stack([np.sin(a) * np.cos(e) * r, C[1] - np.cos(a) * np.cos(e) * r, C[2] + np.sin(e) * r], -1)
# the mass: eleven locks of very different width, ends at different heights; seven more lie over them, cross them and end free
NL = 11; QB = np.array([-1, -.86, -.56, -.46, -.20, -.08, .15, .25, .52, .63, .88, 1.]); HEND = np.array([1.285, 1.165, 1.075, .985, 1.030, .872, .985, .915, 1.090, 1.130, 1.245]); HGAP = np.array([1.40, 1.22, 1.22, 1.10, 1.06, 1.06, 1.10, 1.16, 1.22, 1.42])
LIFT = np.array([.0020, .0000, -.0025, .0015, -.0025, .0020, -.0025, .0015, -.0025, .0005, .0020])
OVER = [((1.618, -.34), (1.30, -.02), 1.000, .190), ((1.618, .06), (1.26, .26), .965, .165), ((1.618, .50), (1.32, .33), 1.085, .180), ((1.618, -.70), (1.34, -.46), 1.120, .175), ((1.618, .80), (1.36, .62), 1.180, .150), ((1.560, -.02), (1.20, -.20), .905, .110), ((1.618, -.92), (1.40, -.80), 1.215, .110)]      # start (height, q), a place it passes, height of its end, half width
def over(n, w, z, off=0., fine=False):
    """a free lock over the mass"""
    (z0, q0), (z1, q1), e, h = OVER[n]; w, z = np.broadcast_arrays(np.asarray(w, float), np.asarray(z, float)); t = np.clip((z0 - z) / (z0 - e), 0, 1); u = (z0 - z) / (z0 - z1); c = q0 + (q1 - q0) * u * (1.35 - .35 * u); hw = h * np.interp(t, [0, .12, .45, .8, 1], [.45, .80, 1., .66, 0]); q = np.clip(c + hw * w, -1, 1); p = surf(q, z); d = surf(np.clip(q + 3e-3, -1, 1), z) - surf(np.clip(q - 3e-3, -1, 1), z); m = un(np.cross(d, [0, 0, 1.])); o = p - [0, -.03, 0]; o[..., 2] = 0; m = m * np.sign((m * o).sum(-1))[..., None]
    r = np.interp(t, [0, .10, .5, .85, 1], [-.0070, -.0005, .0000, .0020, .0060]) + .0085 * (1 - w * w) ** .8 * ss(-.08, .09, t); r = r + (.0010 * np.sin(w * 8 + 7 * t + n) if fine else 0); return p + m * (r + off * np.minimum(1, hw / .02))[..., None]
def lock(i, w, z, off=0., fine=False):
    """lock i under the band; w -1..1"""
    w, z = np.broadcast_arrays(np.asarray(w, float), np.asarray(z, float)); a, b = QB[i], QB[i + 1]; c, h = (a + b) / 2, (b - a) / 2; gz = np.where(w < 0, HGAP[i - 1] if i else 1.42, HGAP[i] if i < NL - 1 else 1.42); e = HEND[i]; t = np.clip((gz - z) / (gz - e), 0, 1); k = np.where(t > 0, (1 - t ** 2.1) ** .85 * (1 + .34 * np.sin(np.minimum(t * 2.2, 1) * PI)), 1.); k = np.where(z <= e + 1e-6, 0, k); off = off * np.minimum(1, k * 2.5 + .08)
    q = c + h * w * k + (.05 * math.sin(i * 2.2 + 1) - .02 * np.sign(c)) * t ** 1.5; q = np.clip(q, -1, 1); return bump(surf(q, z), surf(np.clip(q + 2e-3, -1, 1), z) - surf(np.clip(q - 2e-3, -1, 1), z), i, w, z, off, fine, ss(1.612, 1.53, z))
def bump(p, d, i, w, z, off, fine, grow):
    n = un(np.cross(d, [0, 0, 1.])); o = p - [0, -.03, 0]; o[..., 2] = 0; n = n * np.sign((n * o).sum(-1))[..., None]; r = (np.minimum(.0060, 3.4e-2 * (QB[i + 1] - QB[i])) * np.sqrt(np.clip(1 - w * w, 0, 1)) - .0050 + LIFT[i]) * (.12 + .88 * grow)
    if fine: r = r + (.0011 * np.sin(w * 7.5 + 2.4 * np.sin(z * 9 + i) + i * 2) + .0006 * np.sin(w * 17 + 3 * np.sin(z * 13 + i * 2))) * (.45 + .55 * grow)
    return p + n * (r + off)[..., None]
def lockcap(i, w, e, off=0., fine=False):
    w, e = np.broadcast_arrays(np.asarray(w, float), np.asarray(e, float)); q = QB[i] + (QB[i + 1] - QB[i]) * (w + 1) / 2; p = cap(q, e); n = un(p - C); g = ss(PI / 2, .5, e); r = (.0080 * np.sqrt(np.clip(1 - w * w, 0, 1)) - .0050 + LIFT[i]) * .05 * g
    if fine: r = r + (.0011 * np.sin(w * 7.5 + i * 2 + e) + .0006 * np.sin(w * 17 + i * 2)) * .45 * g
    return p + n * (r + off)[..., None]
HT_ = .0085                                                             # thickness of the mass
FEND = [1.432, 1.310]
# the two front strands (her left 1, her right -1): from under the band along the cheek, then down over the shoulder piece; of different length and place
# angle under the band; (height, place on the edge of the mass); (angle round the neck, length down the shoulder piece); half width; twist from, to
STRAND = {-1: (57, [(1.575, .95), (1.525, .97), (1.478, .96)], [(74, .078), (64, .118), (56, .158), (50, .196), (46, .228)], .0150, -.45, .9), 1: (66, [(1.578, .90), (1.530, .925), (1.484, .955)], [(84, .084), (74, .108), (64, .132), (56, .150)], .0135, .35, -.8)}
_fg = {}
def front_line(k):
    """its middle line, half width, outward direction, 121 points: a spline through places on the hair and on the shoulder piece, kept clear in one soft curve"""
    if k not in _fg:
        a0, up, dn, wd, t0, t1 = STRAND[k]; c0 = band(np.radians([a0]), -.0035, -.0040)[0]; n0 = np.array([math.sin(math.radians(a0)), -math.cos(math.radians(a0)), 0]); q, N_, G_ = [c0], [n0], [.45 * wd]
        for z, u in up: x = surf(np.array([u]), z)[0]; m = un(np.array([.80, -.60, 0])); q.append(x + m * (.0065 if k < 0 else .0105)); N_.append(m)
        for ang, s_ in dn:
            c = CP.col(math.radians(ang), .0105); L_ = np.linspace(0, .44, len(c)); g = lambda s: np.array([np.interp(s, L_, c[:, i]) for i in range(3)]); tg = un(g(s_ + .01) - g(s_ - .01)); sd = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0]); m = np.cross(sd, tg); m = m * np.sign(m @ [math.sin(math.radians(ang)), -math.cos(math.radians(ang)), .4]); q.append(g(s_) + m * (.0095 + wd * .40)); N_.append(un(m))
        c = spline(np.array(q), 121); t = np.linspace(0, 1, 121); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(q), axis=0), axis=1))]; n = np.stack([np.interp(t, l / l[-1], np.array(N_)[:, i]) for i in range(3)], -1); n = gaussian_filter(n, (6, 0), mode='nearest'); c = gaussian_filter(c, (6.5, 0), mode='nearest'); hw = wd * np.interp(t, [0, .10, .35, .70, .90, 1], [.55, .85, 1., .78, .36, 0]); _fg[k] = c * [k, 1, 1], hw, un(n * [k, 1, 1]), t0 + (t1 - t0) * t
    return _fg[k]
def strand_rows(k, n):
    """n places along the strand for the game mesh, closer together where it bends"""
    c = front_line(k)[0]; d = np.linalg.norm(np.diff(c, axis=0), axis=1); t = un(np.diff(c, axis=0)); b = np.r_[0, np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))]; b = gaussian_filter(b, 3); w = np.r_[0, np.cumsum(d / d.sum() + .9 * b / b.sum())]; return np.interp(np.linspace(0, 1, n), w / w[-1], np.linspace(0, .955, 121))
def strand(k, u, S, fine=False):
    """rings of the strand: u 0 (root) .. 1 (tip), S points round; flat oval, turned slowly along its length"""
    c, hw, n, tw = front_line(k); u = np.asarray(u, float) * 120; g = lambda A: map_coordinates(A, [u], order=1) if A.ndim == 1 else np.stack([map_coordinates(A[:, i], [u], order=1) for i in range(3)], -1); C_, h, N_, w = g(c), g(hw), g(n), g(tw) * .62; tg = un(g(np.gradient(c, axis=0))); N_ = un(N_ - tg * (N_ * tg).sum(1)[:, None]); B_ = np.cross(tg, N_); X = B_ * np.cos(w)[:, None] + N_ * np.sin(w)[:, None]; Y = N_ * np.cos(w)[:, None] - B_ * np.sin(w)[:, None]; a = np.linspace(0, 2 * PI, S, endpoint=False); rr = 1 + (.045 * np.sin(a * 9 + 3 * np.sin(u[:, None] * .05)) + .03 * np.sin(a * 17 + 1 + u[:, None] * .04) if fine else 0 * u[:, None])
    return C_[:, None] + (h[:, None] * rr * np.cos(a))[..., None] * X[:, None] + (h[:, None] * rr * np.sin(a) * .52)[..., None] * Y[:, None]
FEND = [1.432]
def forelock(k, j, w, z, off=0., fine=False):
    """the broad lock at the face, over the front edge of the mass; k side"""
    w, z = np.broadcast_arrays(np.asarray(w, float), np.asarray(z, float)); z0, e = 1.6215, FEND[0]; t = np.clip((z0 - z) / (z0 - e), 0, 1)
    c = np.interp(t, [0, .35, .7, 1], [.88, .915, .935, .955]); h = np.interp(t, [0, .15, .5, .8, 1], [.10, .095, .075, .050, .0]); q = np.minimum(c + h * w, 1.02); p = surf(np.minimum(q, 1) * k, z); d = surf(np.clip(q + 2e-3, -1, 1) * k, z) - surf(np.clip(q - 6e-3, -1, 1) * k, z); n = un(np.cross(d, [0, 0, 1.])); o = p - [0, -.03, 0]; o[..., 2] = 0; n = n * np.sign((n * o).sum(-1))[..., None]
    r = .0060 * np.sqrt(np.clip(1 - w * w, 0, 1)) * ss(-.05, .2, t) + np.interp(t, [0, .12, .6, 1], [-.0010, .0006, .0012, .006]) + (.0008 * np.sin(w * 7 + 9 * t) if fine else 0); out = p + n * (r + off * np.minimum(1, h / .03 + .05))[..., None]; out[..., 1] -= .010 * np.interp(t, [0, .5, 1], [0, .2, 1.]); return out
def strands(p):
    """light and dark of the single strands, for the preview: from the parting down over the skull to the band, then down the length"""
    x, y, z = p[:, 0], p[:, 1] - C[1], p[:, 2]; top = ss(1.615, 1.630, z + .010 * (y < 0) - .004); u = np.arctan2(z - 1.60, -y) * 1.0 + np.abs(x) * 5.0; xe, ye = edge_(z); ya, yb = ye, np.maximum(np.interp(z, [.85, 1.1, 1.3, 1.46, 1.622], [.20, .19, .14, .09, .056]), ye + .03); sx = np.clip(x / (np.interp(z, WZ, WW) + .004), -1, 1); sg = np.where(x < 0, -1, 1); v = np.arctan2(sx, 1 - np.clip((p[:, 1] - ya) / (yb - ya), 0, 1.3)); bk = ss(.40, .60, (p[:, 1] - ya) / (yb - ya)) * ss(.98, .80, np.abs(sx)); v = v * (1 - bk) + sg * (PI - np.arcsin(np.abs(sx))) * bk; q = u * 60 * top + v * 40 * (1 - top); n = np.sin(q * 1.0) * .4 + np.sin(q * 2.3 + 1.1) * .35 + np.sin(q * 4.7 + .4) * .25; line = np.exp(-(x / .0016) ** 2) * top * (z > 1.655); return 1 + .10 * n - .34 * line
# ---- headband
def band(a, h, off):
    """on the hair at the height of the brow, lower behind; h height over its middle"""
    a, h, off = np.broadcast_arrays(np.asarray(a, float), h, off); b = np.abs(wrapa(a)); zc = np.interp(b, [0, .5, 1.6, PI], [1.6315, 1.6300, 1.6250, 1.6170]); z = zc + h; e = np.clip((z - C[2]) / .085, -.24, .4); r = skull(a, 0 * a) + .0070 + .0015 * np.sin(b) ** 2 + .0020 * ss(1.7, PI, b); return np.stack([np.sin(a) * (r + off), C[1] - np.cos(a) * (r + off), z], -1)
JC = band(np.zeros(1), .0125, 0.)[0]                                                 # middle of the jewel: a round disc that sits on the band and rises above it
_ja, _je = np.meshgrid(np.linspace(-.17, .17, 9), [.10, .16, .22, .28]); JC[1] = min(float(band(np.linspace(-.17, .17, 9), 0., .0016)[:, 1].min()), float((C[1] - np.cos(_ja) * np.cos(_je) * (skull(_ja, _je) + vol(_ja, _je))).min())) + .0010      # in front of the band and of the hair above it
def jewel(n, fine):
    """rows of rings from the back rim over the raised edge and the plate with its star to the setting of the stone; n points round"""
    th = np.linspace(0, 2 * PI, n, endpoint=False); q = np.abs(((th / (PI / 2) + .5) % 1) - .5) * 2; pt = np.clip(1 - q / (.22 if fine else .19), 0, 1) * np.where(np.abs(np.cos(th)) > .7, .0070, .0045); R = .0205 + pt; dirs = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); s8 = np.abs(((th / (PI / 4)) % 1) - .5) * 2; ray = ss(.35, 1., s8) if fine else (np.arange(n) % 2 == 0) * 1.
    def at(r, h): p = JC + dirs * np.broadcast_to(r, n)[:, None]; p[:, 1] = JC[1] + (p[:, 0] - JC[0]) ** 2 * 8 - h; return p
    rows = [at(R - .001, -.0045), at(R, .0006), at(np.minimum(R - .0014, .0195), .0040), at(.0168, .0040), at(.0160, .0018 + .0010 * ray), at(.0118, .0020 + .0030 * ray), at(.0112, .0052), at(.0096, .0052), at(.0092, .0036)]; return rows if fine else [rows[0], rows[1], rows[2], rows[4], rows[6], rows[8]]
def stone(n, m): rr = np.linspace(.0094, .0006, m) if m > 2 else np.array([.0104, .0054]); th = np.linspace(0, 2 * PI, n, endpoint=False); d = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); o = [];  [o.append(JC + d * r - [0, .0036 + .0052 * math.sqrt(max(1 - (min(r, .0096) / .0097) ** 2, 0)), 0]) for r in rr]; return np.array(o)
if __name__ == '__main__':
    m = Mesh(); V, F, o = [], [], 0
    for i in range(NL):
        w = np.linspace(-1, 1, 29); e = np.linspace(PI / 2 - .02, 0, 50)[:-1]; z = np.r_[np.linspace(1.622, 1.25, 70), np.linspace(1.25, HEND[i], 70)[1:]] if HEND[i] < 1.25 else np.linspace(1.622, HEND[i], 110); O = np.concatenate([lockcap(i, w[None], e[:, None], 0, True), lock(i, w[None], z[:, None], 0, True)]); I = np.concatenate([lockcap(i, w[None], e[:, None], -.006), lock(i, w[None], z[:, None], -HT_)]); rows = np.concatenate([O, I[:, ::-1]], 1); v, f = grid(rows, cap1=True); f = outward(v, f); V.append(v); F += [[x + o for x in q] for q in f]; o += len(v)
    def closed(fn, z0, e):
        global V, F, o
        w = np.linspace(-1, 1, 21); z = np.linspace(z0, e, 80); O = fn(w[None], z[:, None], 0, True); I = fn(w[None], z[:, None], -.0045); v, f = grid(np.concatenate([O, I[:, ::-1]], 1), cap0=True, cap1=True); f = outward(v, f); V.append(v); F += [[x + o for x in q] for q in f]; o += len(v)
    for k in (1, -1):
        closed(lambda *a: forelock(k, 0, *a), 1.6215, FEND[0]); v, f = grid(strand(k, np.linspace(0, .995, 150), 48, True), cap0=True, cap1=True); f = outward(v, f); V.append(v); F += [[x + o for x in q] for q in f]; o += len(v)
    for n in range(len(OVER)): closed(lambda *a: over(n, *a), OVER[n][0][0], OVER[n][2])
    m.add('Hair', np.vstack(V), F, HAIR)
    a = np.linspace(0, 2 * PI, 240, endpoint=False); prof = [(-.0075, -.004), (-.0075, .0012), (-.0068, .0020), (-.0055, .0020), (-.0050, .0012), (.0050, .0012), (.0055, .0020), (.0068, .0020), (.0075, .0012), (.0075, -.004)]; v, f = grid(np.array([band(a, h, o_) for h, o_ in prof])); m.add('Strap', v, outward(v, f), STRAP)
    v, f = grid(np.array(jewel(192, True))); m.add('Jewel.gold', v, outward(v, f), GOLD); v, f = grid(stone(96, 12), cap1=True); m.add('Jewel.stone', v, outward(v, f), STONE)
    m.save(P / 'work/hair.npz'); print({n: len(q[1]) for n, q in m.p.items()}, 'z', m.p['Hair'][0][:, 2].min(), m.p['Hair'][0][:, 2].max())
