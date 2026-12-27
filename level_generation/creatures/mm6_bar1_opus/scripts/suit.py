"""Step 1c: the whole costume as surface functions. fine=True gives the detailed mesh (folds, scales, cord, hooks), fine=False the game mesh; both come from the same functions. Heights are read off the raw sprite
(work/tmp/nat_sta*.png, native_sheet.py). Writes work/suit.npz (detailed); low.py uses build(False)."""
import sys
from base import *
from scipy.interpolate import PchipInterpolator as PC
STEEL, GOLD, STONE, RED, GLOVE, BOOT, SOLE, FUR, SCALE, BLADE = (.42, .60, .80), (.86, .66, .20), (.55, .30, .32), (.62, .13, .06), (.52, .30, .28), (.33, .19, .18), (.05, .04, .04), (.55, .72, .84), (.50, .67, .80), (.86, .93, .96)
S_ = json.loads((P / 'scripts/face.json').read_text()); KP = S_['k']; CZ = lambda py: S_['z0'] - (np.asarray(py, float) - 556) * KP
_rng = np.random.RandomState(11); _WV = _rng.randn(3, 40, 4)
def noise(u, v, f, s=0):
    """smooth noise about -1..1, period 1 in u"""
    o = 0
    for i in range(7): a, b, c, d = _WV[s % 3, i + 7 * (s // 3)]; ku = int(round(a * f)) or 1; o = o + np.sin(TW * (ku * u + b * f * v) + c * 6) * (.6 + .3 * math.tanh(d))
    return o / 3.
def per(tab):
    """symmetric curve over the angle (degrees, 0 in front)"""
    t = np.array(tab, float); f = PC(np.r_[-t[1:3][::-1, 0], t[:, 0], 360 - t[-3:-1][::-1, 0]], np.r_[t[1:3][::-1, 1], t[:, 1], t[-3:-1][::-1, 1]]); return lambda a: f(np.degrees(np.abs(wrap_(a))))
def cols(d): d = np.asarray(d, float); return np.radians(np.r_[d, (360 - d[(d > 0) & (d < 180)])[::-1]])
def ring_grid(rows): v, f = grid(np.array(rows)); return v, f
def slab(O, I, close_u=False):
    """outer and inner grid (R, S, 3) joined all round their border: a closed thick sheet"""
    R, S = O.shape[:2]; v = np.concatenate([O.reshape(-1, 3), I.reshape(-1, 3)]); n = R * S; q = lambda r, s: r * S + s % S; F = []; SS = S if close_u else S - 1
    for r in range(R - 1):
        for s in range(SS): a, b, c, d = q(r, s), q(r, s + 1), q(r + 1, s + 1), q(r + 1, s); F += [[a, b, c, d], [n + d, n + c, n + b, n + a]]
    for s in range(SS): F += [[n + q(0, s), n + q(0, s + 1), q(0, s + 1), q(0, s)], [q(R - 1, s), q(R - 1, s + 1), n + q(R - 1, s + 1), n + q(R - 1, s)]]
    if not close_u:
        for r in range(R - 1): F += [[q(r, 0), q(r + 1, 0), n + q(r + 1, 0), n + q(r, 0)], [n + q(r, S - 1), n + q(r + 1, S - 1), q(r + 1, S - 1), q(r, S - 1)]]
    return v, outward(v, F)
def join(parts):
    V, F, o = [], [], 0
    for v, f in parts: V.append(np.asarray(v)); F += [[int(x) + o for x in q] for q in f]; o += len(v)
    return np.vstack(V), F
def basis(n, up=(0, 0, 1)): n = un(n); a = un(np.cross(up, n)); return a, np.cross(n, a), n
def dome(c, n, r, h, fine, S=8, sq=1., gold=True, up=(0, 0, 1)):
    """a stone in a gold setting"""
    a, b, n = basis(n, up); S = 40 if fine else S; t = np.linspace(0, TW, S, endpoint=False); e = np.cos(t)[:, None] * a + sq * np.sin(t)[:, None] * b
    pr = [(1, -.3), (1, .35), (.97, .55), (.90, .66), (.82, .60), (.76, .40), (.70, .55), (.55, .85), (.30, .98), (.1, 1.)] if fine else [(1, -.3), (1, .5), (.72, .55)]; rows = [c + e * r * x + n * h * y for x, y in pr]; v, f = grid(np.array(rows), cap1=True); v[-1] = c + n * h; return v, outward(v, f)
# ---------------------------------------------------------------- breast pieces and back plate
C_TOP = per([(0, 1.196), (10, 1.208), (24, 1.240), (38, 1.290), (48, 1.312), (57, 1.300), (70, 1.262), (88, 1.240), (106, 1.246), (122, 1.280), (138, 1.338), (148, 1.354), (165, 1.348), (180, 1.340)])
C_BOT = per([(0, 1.146), (14, 1.133), (35, 1.126), (60, 1.128), (90, 1.142), (120, 1.164), (150, 1.186), (180, 1.200)])
_RB = np.maximum(TR.r, gaussian_filter(TR.r, (6, 9), mode=('nearest', 'wrap')) - .002)
def _rc(a, z):
    """the metal bridges the hollow between the breasts and passes under the arm without following it"""
    d = np.degrees(np.abs(wrap_(a))); lim = np.interp(d, [44, 58, 74, 112, 130], [1.40, 1.285, 1.232, 1.232, 1.40]); ze = np.minimum(z, lim); r = map_coordinates(np.pad(_RB, ((0, 0), (0, 1)), mode='wrap'), [np.interp(ze, TR.z, np.arange(len(TR.z))), (np.asarray(a) % TW) / TW * TR.S], order=1)
    k = np.exp(-(d / 13.) ** 2); return r + k * .011 * ss(1.215, 1.17, z) * ss(1.12, 1.15, z)
def cuirass(a, t, off=0., fine=True):
    a, t = np.broadcast_arrays(a, t); lo, hi = C_BOT(a), C_TOP(a); z = lo + (hi - lo) * t; r = _rc(a, z) + .0045 + off
    if fine:
        H = hi - lo; e = np.minimum(t, 1 - t) * H; r = r + .0026 * np.sqrt(np.clip(1 - ((e - .0040) / .0042) ** 2, 0, 1)) - .0008 * np.exp(-((e - .0095) / .0012) ** 2)
        b = np.abs(wrap_(a - PI)) * .085; r = r + .0022 * np.sqrt(np.clip(1 - ((b - .0042) / .0036) ** 2, 0, 1)) - .0030 * np.exp(-(b / .0010) ** 2)      # the seam down the back, a gold edge on each side
    return np.stack([np.sin(a) * r, np.interp(z, TR.z, TR.yc) - np.cos(a) * r, z], -1)
def build_cuirass(fine):
    a = np.linspace(0, TW, 420, endpoint=False) if fine else cols([0, 9, 21, 34, 47, 58, 72, 90, 108, 124, 140, 158, 172, 180]); t = np.linspace(0, 1, 90) if fine else np.array([0, .075, .27, .48, .72, .925, 1.])
    O = cuirass(a[None], t[:, None], 0. if fine else .0006, fine); lo = np.array([cuirass(a, 0. * a, -.0050, False)]) + [0, 0, .012]; hi = np.array([cuirass(a, 0 * a + 1, -.0050, False)]) - [0, 0, .010]; rows = np.concatenate([lo, O, hi]); return ring_grid(rows)
def on_c(deg, z, off=.004): a = math.radians(deg); r = float(_rc(np.array([a]), np.array([float(z)]))[0]) + .0045 + off; return np.array([math.sin(a) * r, float(np.interp(z, TR.z, TR.yc)) - math.cos(a) * r, z]), un([math.sin(a), -math.cos(a), .0])
def hooks(fine):
    o = []
    for z in (1.248, 1.293):
        c, n = on_c(180, z, .0022); w, h = .0150, .0036; a = np.linspace(-1, 1, 24 if fine else 4); prof = [(-h, -.002), (-h, .0012), (-h * .5, .0026), (h * .5, .0026), (h, .0012), (h, -.002)] if fine else [(-h, -.002), (0, .0026), (h, -.002)]
        g = np.array([[c + [x * w, y + (.0022 if abs(x) > .75 else 0) * (y > 0), dz * (1.35 if abs(x) > .72 else 1)] for dz, y in prof] for x in a]); v, f = grid(g, close_u=False); k = len(prof); f = [list(q) for q in f] + [list(range(k)), [len(v) - k + i for i in range(k)][::-1]]; t = tri(f); o.append((v, f))
    v, f = join(o); fl = tri([f[0]])[0]; nr = np.cross(v[fl[1]] - v[fl[0]], v[fl[2]] - v[fl[0]]); return v, f
def studs(fine):
    c, n = on_c(0, 1.168, .0); o = {'Stud': dome(c, n + [0, 0, -.1], .0165, .012, fine)}
    for k, s in (('L', 1), ('R', -1)):
        
        for nm, a, t, w, R_ in (('StrapF.', 48 * s, 0., [0, -1, .25], .0185), ('StrapB.', 180 - 34 * s, 1., [0, 1, .55], .0170)):
            p0, p1 = cuirass(np.radians([a]), np.ones(1), 0., False)[0], pad(k, np.array([.10]), np.array([t]), np.zeros(1), False)[0]; c = p0 * .5 + p1 * .5; q = BODY.near(c[None], .2)[2][0]; n = un(w); c = q + n * max((c - q) @ n, .006); o[nm + k] = dome(c, n, R_, .012, fine, 8 if t == 0 else 7)
    return o
# ---------------------------------------------------------------- shoulder plates: broad wings rising outwards
def pad(k, u, s, off=0., fine=True):
    """u 0 at the neck .. 1 at the outer edge, s 0 in front .. 1 behind"""
    sg = 1 if k == 'L' else -1; u, s = np.broadcast_arrays(np.asarray(u, float), s); ar = np.sin(PI * s) ** .75
    F0, F1, B0, B1 = np.array([.092, -.094, 1.320]), np.array([.236, -.078, 1.366]), np.array([.088, .050, 1.373]), np.array([.234, .070, 1.374])
    lin = lambda p, q, t: p + (q - p) * t[..., None]; fr, bk = lin(F0, F1, u), lin(B0, B1, u); fr[..., 2] -= .006 * np.sin(PI * u); fr[..., 1] -= .012 * np.sin(PI * u); bk[..., 1] += .016 * np.sin(PI * u)
    h = .040 * (1 - u) ** 1.2 + .014 + .034 * u ** 1.5; h = h + np.where(s < .5, (B0[2] - F0[2]) * .30 * (1 - u) * (1 - 2 * s), 0); q = fr * (1 - s)[..., None] + bk * s[..., None]; q[..., 2] += h * ar; q[..., 0] += (.012 * np.sin(PI * s)) * u - .006 * np.sin(PI * s) * (1 - u)
    q[..., 2] += _look2(_plift(), u, s); c_ = ss(.66, 1., u); q[..., 2] += .016 * c_ * (.35 + .65 * ar); q[..., 0] += .010 * c_; q[..., 1] += .010 * c_ * (2 * s - 1); e_ = ss(.13, 0, np.minimum(s, 1 - s)); q[..., 2] += .007 * e_ * ss(.1, .4, u); q = q * [sg, 1, 1]      # a bowl: the outer edge curls up, front and back edge a little
    if fine is not None: q = q + _pn(k, u, s) * (off + (_prim(u, s) if fine else 0))[..., None]
    return q
_PL = []
def _look2(M, u, s): return map_coordinates(M, [np.clip(u, 0, 1) * (M.shape[0] - 1), np.clip(s, 0, 1) * (M.shape[1] - 1)], order=1) if M is not None else 0.
def _plift():
    """how far the plate has to rise to lie 7 mm over the shoulder"""
    if not _PL:
        _PL.append(None); U, S = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 50), indexing='ij'); q = pad('L', U, S, None, None).reshape(-1, 3); t = BODY.ray(q * [1, 1, 0] + [0, 0, 1.6], [0, 0, -1.], .5)[0]; top = np.where(np.isfinite(t) & (q[:, 0] < .24), 1.6 - t, 0); gap = .007 - (q[:, 2] - top); near = BODY.near(q, .3); so = ((q - near[2]) * near[4]).sum(1); lack = np.where((top > 1.30) & (so < .007), np.maximum(gap, 0), 0).reshape(U.shape); lack[:, :4] *= np.linspace(0, 1, 4)[None]; lack[:, -4:] *= np.linspace(1, 0, 4)[None]; g = lack
        for _ in range(3): g = np.maximum(gaussian_filter(g, 2.5), lack * .9)
        _PL[0] = gaussian_filter(g, 1.2); print('shoulder plates lifted mm, at most', (1e3 * g.max()).round(1))
    return _PL[0]
def _pn(k, u, s):
    e = 1e-3; du = pad(k, np.minimum(u + e, 1), s, 0, None) - pad(k, np.maximum(u - e, 0), s, 0, None); ds = pad(k, u, np.minimum(s + e, 1), 0, None) - pad(k, u, np.maximum(s - e, 0), 0, None); n = un(np.cross(du, ds)); return n * np.sign(n[..., 2:] + 1e-9)
def _prim(u, s):
    d = np.minimum(np.minimum(s, 1 - s) * .19, np.minimum(u + .05, 1 - u) * .165); m = np.abs(u - .56) * .165; return .0056 * np.sqrt(np.clip(1 - ((d - .0058) / .0066) ** 2, 0, 1)) - .0009 * np.exp(-((d - .0140) / .0014) ** 2) + .0013 * np.sqrt(np.clip(1 - (m / .0028) ** 2, 0, 1)) * ss(.004, .012, d)
def build_pad(k, fine):
    u = np.linspace(0, 1, 90) if fine else np.array([0, .28, .55, .76, .91, 1.]); s = np.linspace(0, 1, 110) if fine else np.array([0, .075, .24, .44, .62, .80, .925, 1.]); U, S = np.meshgrid(u, s, indexing='ij'); O = pad(k, U, S, np.zeros(U.shape), fine); D = np.minimum(np.minimum(S, 1 - S) * .19, (1 - U) * .165); r_ = np.sqrt(np.clip(1 - ((D - .0058) / .0080) ** 2, 0, 1)); O = O if fine else pad(k, U, S, .0052 * (D < .016) * (U > .1), False); I = pad(k, U, S, -.0050 - .0050 * r_, False); return slab(O, I)      # a thick round rim
# ---------------------------------------------------------------- choker and circlet
NC = np.array([0, -.020, 1.413]); _nt = math.atan2(.040, .100)
def neck_ring(a, h, off):
    a, h = np.broadcast_arrays(np.asarray(a, float), h); d = np.stack([np.sin(a), -np.cos(a) * math.cos(_nt), -np.cos(a) * math.sin(_nt)], -1); o = NC + np.array([0, -math.sin(_nt), math.cos(_nt)]) * h[..., None]; r = NT.ray(o.reshape(-1, 3), d.reshape(-1, 3), .2)[0].reshape(a.shape); return o + d * (np.minimum(np.where(np.isfinite(r), r, .06), np.interp(np.degrees(np.abs(wrap_(a))), [0, 60, 90, 130, 180], [.060, .064, .062, .064, .062])) + off)[..., None]
_H = Mesh.load(P / 'work/head.npz').p['Skin']; NT = Tree(_H[0], tri(np.asarray(_H[1])))
def choker(fine):
    a = np.linspace(0, TW, 260, endpoint=False) if fine else np.linspace(0, TW, 14, endpoint=False); w = .0085
    pr = [(-1, -.002), (-1, .0030), (-.80, .0046), (-.62, .0030), (0, .0032), (.62, .0030), (.80, .0046), (1, .0030), (1, -.002)] if fine else [(-1, -.003), (-1, .0040), (1, .0040), (1, -.003)]; b = np.degrees(np.abs(wrap_(a))); rows = [neck_ring(a, w * y * np.interp(b, [0, 60, 180], [1.1, 1., .85]), o + (.0008 * np.maximum(np.cos(a * 26), 0) * (abs(y) < .1) if fine else 0)) for y, o in pr]; rows = [gaussian_filter1d(r, 6 if fine else .6, axis=0, mode='wrap') for r in rows]; return ring_grid(rows)
def choker_stone(fine): p = neck_ring(np.zeros(1), np.zeros(1), .003)[0]; return dome(p, np.array([0, -1, .25]), .0115, .008, fine, 8)
def brow(x, z, off): t = NT.ray(np.c_[x, np.full(len(x), -.6), z], [0, 1, 0])[0]; p = np.c_[x, t - .6, z]; n = NT.near(p)[4]; return p + un(n) * off
CIR_Z = 1.6035
def circlet(fine):
    """small gold band with stones, light blue and turquoise, on the forehead"""
    n = 150 if fine else 13; x = np.linspace(-.066, .066, n) + 1.3e-5; z = CIR_Z + .010 * (np.abs(x) / .066) ** 2; h = .0060 - .0016 * (np.abs(x) / .066); L_ = []
    pr = [(-1, -.002), (-1, .0020), (-.7, .0030), (-.45, .0020), (.45, .0020), (.7, .0030), (1, .0020), (1, -.002)] if fine else [(-1, -.0025), (-1, .0028), (1, .0028), (1, -.0025)]; g = np.array([brow(x, z + h * y, o) for y, o in pr]); v, f = grid(g, close_u=False); t = tri(f); nr = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]).sum(0); return v, (f if nr[1] < 0 else [q[::-1] for q in f])
def circlet_stones(fine):
    c = brow(np.array([1.3e-5]), np.array([CIR_Z + .003]), .002)[0]; o = [dome(c, [0, -1, .15], .0085, .0065, fine, 8, 1.25)]
    for x in (.0165, .030, .043):
        for s in (1, -1): c = brow(np.array([x * s]), np.array([CIR_Z + .010 * (x / .066) ** 2 + .001]), .002)[0]; o.append(dome(c, [s * x * 9, -1, .15], .0058 - .03 * (x - .016), .0042, fine, 5))
    return join(o)
# ---------------------------------------------------------------- belt, hip strap
B_Z = per([(0, .992), (25, 1.000), (55, 1.018), (90, 1.038), (130, 1.058), (180, 1.066)]); B_H = per([(0, .036), (25, .034), (60, .028), (100, .026), (180, .028)])
def tr_pt(a, z, off): return TR.pt(a, z, off)
def belt(a, y, off, fine):
    z = B_Z(a) + B_H(a) * y
    if fine:
        e = (1 - np.abs(y)) * B_H(a); off = off + .0022 * np.sqrt(np.clip(1 - ((e - .0036) / .0036) ** 2, 0, 1)); s = a / TW * 15; d = np.hypot((s - np.round(s)) / 15 * TW * .11, y * B_H(a)); off = off + np.where(d < .0088, .0042 * np.sqrt(np.clip(1 - (d / .0088) ** 2, 0, 1)), 0) - .0008 * np.exp(-((d - .0100) / .0012) ** 2); off = off - .0012 * np.exp(-(((s + .5 - np.round(s + .5)) / 15 * TW * .11) / .0012) ** 2)
    return tr_pt(a, z, off)
def build_belt(fine):
    a = np.linspace(0, TW, 900, endpoint=False) if fine else cols([0, 16, 34, 52, 70, 90, 110, 130, 150, 166, 180]); y = np.linspace(-1, 1, 60) if fine else np.array([-1, 0, 1.]); O = [belt(a, 0 * a + q, .0062 + (.0012 if not fine and q == 0 else 0), fine) for q in y]; return ring_grid([belt(a, 0 * a - .8, -.004, False)] + O + [belt(a, 0 * a + .8, -.004, False)])
def buckle(fine): p = belt(np.zeros(1), np.full(1, -.12), .006, False)[0]; return dome(p, [0, -1, -.05], .0265, .0125, fine, 10)
SZ = [(-180, 1.040), (-160, 1.026), (-140, .996), (-120, .966), (-100, .938), (-75, .915), (-50, .915), (-25, .938), (0, .958), (25, .938), (50, .916), (80, .914), (110, .945), (135, .990), (160, 1.028), (180, 1.040)]
S_ZF = PC(*np.array(SZ).T)
def strap(fine):
    a = np.linspace(-PI, PI, 700 if fine else 22, endpoint=False); z = S_ZF(np.degrees(a)); w = .0062; pr = [(-1, -.001), (-1, .0030), (-.8, .0040), (.8, .0040), (1, .0030), (1, -.001)] if fine else [(-1, .000), (0, .0052), (1, .000)]; lift = _fl_off(a, z); return ring_grid([tr_pt(a, z + w * y, lift + o + (.0006 * np.cos(a * 150) * (abs(y) == .8) if fine else 0)) for y, o in pr])
def _fl_off(a, z): d = np.degrees(np.abs(wrap_(a))); return .0032 + .0055 * np.maximum(ss(78, 66, d), ss(112, 124, d))      # over the scale pieces in front and behind
# ---------------------------------------------------------------- the two hanging scale pieces
FW = PC([.60, .672, .682, .70, .75, .80, .85, .90, .94, .985, 1.02], [.003, .008, .016, .025, .042, .059, .078, .098, .112, .121, .122]); BWD = PC([.60, .662, .672, .70, .75, .80, .85, .90, .95, 1.0, 1.055, 1.08], [.004, .012, .030, .055, .088, .110, .124, .131, .128, .118, .095, .09])
def _drape(sgn, z0, z1, X=.14, slope=.10, off=.0052):
    """the depth of a cloth hung from the belt: on the body where it lies on it, straight down where it does not"""
    x, z = np.linspace(-X, X, 141), np.linspace(z1, z0, 190); XX, ZZ = np.meshgrid(x, z, indexing='xy'); o = np.stack([XX, np.full(XX.shape, sgn * .6), ZZ], -1).reshape(-1, 3); t = BODY.ray(o, [0, -sgn, 0.], 1.)[0].reshape(XX.shape); y = np.where(np.isfinite(t), .6 - t, -.6); y = gaussian_filter(y + off, (2, 5)); c0 = len(x) // 2; dx = x[1] - x[0]
    for i in range(c0 + 1, len(x)): y[:, i] = np.maximum(y[:, i], y[:, i - 1] - .75 * dx)
    for i in range(c0 - 1, -1, -1): y[:, i] = np.maximum(y[:, i], y[:, i + 1] - .75 * dx)
    dz = z[0] - z[1]; o = y.copy()
    for i in range(1, len(z)): o[i] = np.maximum(y[i], o[i - 1] - slope * dz)
    return x, z, sgn * gaussian_filter(o, (3, 6))
_DF, _DB = _drape(-1, .64, 1.02), _drape(1, .64, 1.085, .145, .34)
def _dr(D, x, z): xs, zs, m = D; return map_coordinates(m, [np.interp(-z, -zs, np.arange(len(zs))), np.interp(x, xs, np.arange(len(xs)))], order=1)
FZ, BZ = (.985, .668), (1.044, .658)
def scales(x, z, hw):
    """overlapping round scales in staggered rows"""
    w, h = .0215, .0160; j = np.floor(-z / h); best = np.zeros(np.shape(x))
    for q in (j - 1, j, j + 1):
        cx = (np.round(x / w - .5 * (q % 2)) + .5 * (q % 2)) * w; cz = -(q + .5) * h; dx, dz = (x - cx) / (w * .56), (z - cz) / (h * 1.10); r = np.hypot(dx, np.where(dz < 0, dz, dz * .5)); low = np.clip(-(z - cz) / h, -1, 1.2); best = np.maximum(best, np.where(r < 1, .0009 + .0011 * (low + 1) / 2 + .0009 * np.sqrt(np.clip(1 - r ** 4, 0, 1)), 0))
    return best
def flap(front, u, t, off=0., fine=True):
    """u -1..1 across, t 0 at the belt .. 1 at the point"""
    Z, W, D, sg = (FZ, FW, _DF, -1) if front else (BZ, BWD, _DB, 1); u, t = np.broadcast_arrays(np.asarray(u, float), t); g = np.linspace(0, 1.3, 40) if front else np.linspace(PI, PI - 1.3, 40); top = np.interp(np.abs(W(Z[0]) * u), np.sin(g) * TR.R(g, 1.0 + 0 * g), B_Z(g) - .78 * B_H(g)); z = top + (Z[1] - top) * t; z = z + (.012 if front else .02) * (np.abs(u) ** 2.2) * ss(.86, 1., t); x = W(z) * u; y = _dr(D, x, z); w = .0022 * noise(u * .31 + .2, t * .7, 1.6, 0) * ss(.1, .7, t); fold = (-.008 * np.exp(-(u / .34) ** 2) * ss(1.02, .80, t) + .003 * np.exp(-((np.abs(u) - .72) / .3) ** 2)) * ss(.06, .5, t) if front else (.0045 * np.cos(u * PI * 2.6) - .003) * ss(.30, .8, t); r = off + w + fold + (scales(x, z, None) if fine else 0); an = np.arctan2(x, -(y - np.interp(z, TR.z, TR.yc))); r = r - .0075 * ss(-.003, .006, z - B_Z(an) + B_H(an)); return np.stack([x, y + sg * r, z], -1)
def build_flap(front, fine):
    u = np.linspace(-1, 1, 300 if fine else (5 if front else 7)); t = np.linspace(0, 1, 380) if fine else (np.array([0, .16, .33, .50, .67, .84, .955, 1.]) if front else np.array([0, .13, .27, .41, .55, .69, .82, .94, 1.])); O = flap(front, u[None], t[:, None], 0. if fine else .0024, fine); I = flap(front, u[None], t[:, None], -.0028, False); return slab(O, I)
def rim_scales(front, fine):
    """the edge is a row of single round scales, not a cut: down each side to one scale at the point"""
    g = np.linspace(.10, 1, 400); H = .0165; k_ = np.r_[g, np.full(400, 1.)]; u_ = np.r_[np.full(400, 1.), np.linspace(1, 0, 400)]; e = flap(front, u_, k_, 0, False); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]; L_ = l[-1]; n = 7 if front else 8; st = L_ / (n - .5); w = st * .56; N_ = 14 if fine else 4; a = np.linspace(0, PI, N_); o = []
    def P_(x, off, sg): x = np.atleast_1d(np.asarray(x, float)); m = x > L_; y = np.where(m, 2 * L_ - x, x); return flap(front, np.interp(y, l, u_) * np.where(m, -sg, sg), np.interp(y, l, k_), off, False)
    for i, sg in [(i, s) for s in (1, -1) for i in range(n - 1)] + [(n - 1, 1)]:
        c = st * (i + .5) if i < n - 1 else L_; d = P_([c - .005, c + .005], 0, sg); T_ = un(d[1] - d[0]); xc = np.array([0, 0, -1.]) if i == n - 1 else np.array([sg, 0, -.35]); out = un(xc - T_ * (xc @ T_)); p = []
        for off in (.0018, -.0024): q = P_(c + w * np.cos(a), off, sg); q[1:-1] = P_(c + w * np.cos(a[1:-1]), off if fine else -.0003, sg); p.append(q - out * .003 + np.outer(np.sin(a) * (H + .003), out))
        if not fine:                                           # a thin lens: both faces share the round edge, so none can come through the other
            v = np.vstack([(p[0] + p[1]) / 2, [P_(c, .0024, sg)[0] - out * .003 + out * H * .35, P_(c, -.0028, sg)[0] - out * .003 + out * H * .35]]); f = [[j, j + 1, N_] for j in range(N_ - 1)]; nr = np.cross(v[1] - v[0], v[N_] - v[0]); f = f if nr[1] * (-1 if front else 1) > 0 else [x[::-1] for x in f]; o.append((v, f + [[N_ + 1 if j == N_ else j for j in x[::-1]] for x in f])); continue
        v = np.vstack(p); f = [list(range(N_)), list(range(N_, 2 * N_))[::-1]] + ([[j, j + N_, j + N_ + 1, j + 1] for j in range(N_ - 1)] if fine else []); nr = np.cross(v[1] - v[0], v[2] - v[0]); o.append((v, f if nr[1] * (-1 if front else 1) > 0 else [x[::-1] for x in f]))
    return join(o)
def flap_edge(v, front, p):
    """the side edges of the game mesh's scale piece as lines: nearest point on them (middle of both faces), its two vertices and the share of the second"""
    h = len(v) // 2; C = 5 if front else 7; g = np.arange(h).reshape(-1, C); m = (v[:h] + v[h:]) / 2; s = np.concatenate([np.c_[g[:-1, c], g[1:, c]] for c in (0, C - 1)] + [np.c_[g[-1, :-1], g[-1, 1:]]]); a, b = m[s[:, 0]], m[s[:, 1]]; t = np.clip(((p[:, None] - a) * (b - a)).sum(2) / np.maximum(((b - a) ** 2).sum(1), 1e-12), 0, 1); q = a + t[..., None] * (b - a); j = np.linalg.norm(p[:, None] - q, axis=2).argmin(1); i = np.arange(len(p)); return q[i, j], s[j], t[i, j]
# ---------------------------------------------------------------- gloves, arm ring
GL = {'L': .082, 'R': ARM['R'].Lw - .128}                      # where each glove begins along the arm
RINGX = .112
CORD = dict(ring=.108, spiral=(.108, .255, 2.35), wraps=[.283 + .0165 * i for i in range(6)])
def arm_relief(k, x, a):
    """leather folds, seams and, on the left, the gold cord: height, share of gold"""
    A = ARM[k]; o = .0010 * noise(a / TW, x * 6, 2.2, 1); el = np.exp(-((x - A.Le) / .045) ** 2) if k == 'L' else 0 * x
    for x0, p, w, h, t in ((A.Le - .035, .2, .0052, 1.5, .012), (A.Le - .012, -.3, .0050, 1.9, -.008), (A.Le + .014, .4, .0052, 1.8, .010), (A.Le + .040, 0., .0050, 1.3, -.012), (A.Lw - .030, .5, .0040, 1.5, .006), (A.Lw - .012, -.6, .0038, 1.7, -.006), (A.Lw + .004, 2.6, .0036, 1.4, .006), (A.Lw - .050, 2.2, .0044, 1.2, .010), (A.Lw - .075, -1.4, .0050, 1.0, -.012)):
        if k == 'R' and x0 < A.Lw - .11: continue
        e = np.exp(-(wrap_(a - p) / 1.25) ** 2); s = (x - x0 - t * np.sin(wrap_(a - p))) / w; o = o + h * 1e-3 * e * (np.exp(-s * s) - .55 * np.exp(-(s - 1.7) ** 2))
    e = x - GL[k]; o = o + .0018 * np.sqrt(np.clip(1 - ((e - .0045) / .0045) ** 2, 0, 1)) - .0008 * np.exp(-((e - .0115) / .0014) ** 2)
    if k == 'L': o = o - .0016 * np.exp(-((x - CORD['ring']) / .006) ** 2)
    return o
def _cord_low():
    A = ARM['L']; a = np.linspace(0, TW, 12, endpoint=False); o = []
    for x in [CORD['ring']] + [w + .008 for w in CORD['wraps'][::2]]: r = A.R(x + 0 * a, a) + glove_off('L', x + 0 * a); r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2) + .0004; o.append(ring_grid([A.point(x + d, a, r + h) for d, h in ((-.0050, -.0012), (0, .0034), (.0050, -.0012))]))
    return join(o)
def cord(fine):
    """gold cord on the left glove: a ring under the shoulder, a band that winds down to the elbow, turns close together above the wrist"""
    if not fine: return _cord_low()
    A = ARM['L']; o = []; n = 90 if fine else 9; S = 9 if fine else 3; a = np.linspace(0, TW, n, endpoint=False); up = (0, 0, 1); surf = lambda x, q, h: A.point(x, q, A.R(x, q) + glove_off('L', x) + h)
    sm = lambda c, w: gaussian_filter1d(c, w, axis=0, mode='wrap'); x = CORD['ring'] + .003 * np.sin(a); o.append(tube(sm(surf(x, a, .0008), 1.5 if fine else .4), .0034 if fine else .0040, S, up, closed=True)); x0, x1, n_ = CORD['spiral']; t = np.linspace(0, 1, 170 if fine else 17)
    if fine: o.append(tube(gaussian_filter1d(surf(x0 + (x1 - x0) * t, 2.6 + t * n_ * TW / 2.35, .0008), 1.5, axis=0, mode='nearest'), .0029, S, up)); o.append(tube(gaussian_filter1d(surf(x0 + (x1 - x0) * t, 4.8 + t * n_ * TW / 2.35, .0008), 1.5, axis=0, mode='nearest'), .0026, S, up))
    for i, w in enumerate(CORD['wraps'] if fine else CORD['wraps'][::2]): x = w + (.0050 * np.sin(a + i * 2.1) if fine else .008 + 0 * a); o.append(tube(sm(surf(x, a, .0012), 1.5 if fine else .4), .0036 if fine else .0062, S, up, closed=True))
    return join(o)
def glove_off(k, x): return .0022 + (.0050 * ss(GL[k] + .055, GL[k], x) if k == 'R' else .0010 * ss(GL[k] + .03, GL[k], x))
def armring(fine):
    A = ARM['R']; a = np.linspace(0, TW, 160 if fine else 10, endpoint=False); pr = [(-.0155, -.002), (-.0155, .0025), (-.0125, .0050), (-.0065, .0050), (-.0030, .0026), (.0030, .0026), (.0065, .0050), (.0125, .0050), (.0155, .0025), (.0155, -.002)] if fine else [(-.0155, -.003), (-.0145, .0048), (.0145, .0048), (.0155, -.003)]; rad = lambda x: gaussian_filter1d(A.R(np.full(len(a), x), a), 3 if fine else .5, mode='wrap')
    return ring_grid([A.point(np.full(len(a), RINGX + x), a, rad(RINGX) * .5 + rad(RINGX + x) * .5 + o + (0 if fine else .0006)) for x, o in pr])
# ---------------------------------------------------------------- boots
FOOT = np.array([[.0450, .165, -.0470, .155, .0375, .000, 2.0], [.0455, .140, -.0490, .128, .0355, .000, 2.0], [.0480, .116, -.0560, .100, .0350, .000, 2.0], [.0570, .096, -.0640, .066, .0368, .000, 2.1], [.0730, .089, -.0665, .032, .0385, .001, 2.4], [.0900, .0745, -.0600, .0080, .0410, .002, 2.7], [.1050, .0665, -.0280, .0010, .0450, .004, 2.8], [.1230, .0700, .0250, .0004, .0495, .006, 2.7],
    [.1460, .0700, .0780, .0004, .0520, .007, 2.6], [.1680, .0640, .1240, .0006, .0510, .006, 2.5], [.1860, .0500, .1580, .0014, .0440, .004, 2.4], [.1945, .0290, .1830, .0060, .0290, .002, 2.2]])      # a high round toe cap in front of a step under the strap
NSH = 26; ZTOP = .418
class Boot:
    def __init__(s, k, sx):
        s.k, s.sx = k, sx; kn, an = J['lowerleg01.' + k], J['foot.' + k]; s.kn, s.an = kn, an; toe = J['toe2-1.' + k] - an; s.fw = un(np.array([toe[0] * .8, toe[1], 0])); s.sd = np.array([-s.fw[1], s.fw[0], 0]); s.sd = s.sd * np.sign(s.sd[0]) * sx; zz = np.linspace(ZTOP, .185, NSH); m = (bv[:, 0] * sx > 0) & (ba[:, 2] > .5); rows = []
        for z in zz: q = bv[m & (np.abs(bv[:, 2] - z) < .008)]; d = q - s.org(z); f, l = d @ s.fw, d @ s.sd; o = .0050 + .0045 * ss(.33, .40, z); rows.append([f.max() + o, z, f.min() - o, z, (l.max() - l.min()) / 2 + o, (l.max() + l.min()) / 2, 2.0])
        R = np.array(rows); R[:, [0, 2, 4, 5]] = gaussian_filter(R[:, [0, 2, 4, 5]], (1.4, 0), mode='nearest'); s.Q = np.vstack([R, FOOT]); u = np.r_[0, np.cumsum(np.maximum(np.hypot(*np.diff((s.Q[:, :2] + s.Q[:, 2:4]) / 2, axis=0).T), .004))]; s.U = u / u[-1]; s.QF = PC(s.U, s.Q)
    def org(s, z): z = np.asarray(z, float); t = np.clip((z - s.an[2] - .02) / (s.kn[2] - s.an[2]), 0, 1.3)[..., None]; return s.an * [1, 1, 0] + t * (s.kn - s.an) * [1, 1, 0] * ss(0, .1, t)
    def u(s, z): q = np.linspace(0, 1, 3000); return np.interp(-np.asarray(z, float), -np.minimum.accumulate(s.QF(q)[:, 1]) + q * 1e-9, q)
    def uf(s, f): q = np.linspace(.5, 1, 3000); return np.interp(f, np.maximum.accumulate(s.QF(q)[:, 0]) + q * 1e-9, q)
    def pt(s, u, ph, off=0.):
        """u 0 (top) .. 1 (toe tip), ph angle from the front, + outward"""
        u, ph, off = np.broadcast_arrays(np.asarray(u, float), ph, off); q = s.QF(np.clip(u, 0, 1)); n = 2 / q[..., 6]; c, w = np.cos(ph), np.sin(ph); c = np.sign(c) * np.abs(c) ** n; w = np.sign(w) * np.abs(w) ** n; f = (q[..., 0] + q[..., 2]) / 2 + (q[..., 0] - q[..., 2]) / 2 * c; z = (q[..., 1] + q[..., 3]) / 2 + (q[..., 1] - q[..., 3]) / 2 * c; l = np.maximum(np.hypot(q[..., 0] - q[..., 2], q[..., 1] - q[..., 3]) / 2, 1e-4); hw = q[..., 4]; side = q[..., 5] + hw * w
        dx, dz = (q[..., 0] - q[..., 2]) / 2 / l, (q[..., 1] - q[..., 3]) / 2 / l; nx, ny = np.cos(ph) / l, np.sin(ph) / np.maximum(hw, 1e-4); m = np.hypot(nx, ny); f = f + off * nx / m * dx; z = z + off * nx / m * dz; side = side + off * ny / m; return s.org(z) + f[..., None] * s.fw + side[..., None] * s.sd + np.maximum(z, 0)[..., None] * np.array([0, 0, 1.])
def topz(ph): return np.interp(np.abs(wrap_(ph)), [0, .6, 1.5, 2.4, PI], [.414, .412, .402, .392, .390])
def gaps(ph, z):
    """bare skin between the straps behind: 1 in the opening, 0 in the leather"""
    b = np.abs(wrap_(ph - PI)); e = lambda z0, hz, hb: 1 - np.clip(((z - z0) / hz) ** 4 + (b / hb) ** 4, 0, 9); g = np.maximum(e(.334, .030, 1.02), e(.222, .044, .74)); g = np.maximum(g, 1 - np.clip(((z - .286) / .009) ** 4 + ((b - .52) / .30) ** 4, 0, 9)); return np.maximum(g, e(.156, .010, .50))
def boot_relief(b, u, ph, z):
    ln = np.abs(wrap_(ph)); o = 0 * z; g = ss(0, .5, gaps(ph, z)); o = o - .0042 * g
    lap = np.interp(ln, [0, .30, .62, .80], [.340, .346, .392, .412]); on = (z > lap) & (ln < .80); d = np.minimum(z - lap, (.80 - ln) * .05); o = o + np.where(on, .0040 * ss(0, .003, d) + .0010 * np.exp(-((d - .005) / .0014) ** 2), 0)      # the pointed knee piece
    band = np.exp(-((z - topz(ph) + .012) / .009) ** 4) * (1 - on); o = o + .0024 * band
    for z0, w in ((.292, .0055), (.262, .005), (.176, .006), (.142, .005)): o = o + .0014 * np.exp(-((z - z0 - .006 * np.cos(ph * 2)) / w) ** 4) * ss(1.2, 1.7, ln) * (1 - g)      # straps
    for z0, p0, w, h, tl in ((.150, .1, .008, 1.7, .010), (.128, -.5, .007, 2.0, -.008), (.110, .5, .0065, 1.9, .006), (.172, -.3, .0085, 1.4, -.010), (.21, .7, .010, 1.1, .014), (.245, -.6, .010, 1.0, -.012)): s = (z - z0 - tl * np.sin(wrap_(ph - p0))) / w; o = o + h * 1e-3 * np.exp(-(wrap_(ph - p0) / .8) ** 2) * (np.exp(-s * s) - .55 * np.exp(-(s - 1.7) ** 2))
    return o + (.0040 * ss(.0180, .0160, z) - .0010 * np.exp(-((z - .0200) / .0016) ** 2)) * (u > .5)                 # the sole stands out
def boot(b, us, ph, off, fine):
    u0 = b.u(topz(ph)); U = u0[None] + (1 - u0[None]) * us[:, None]; H = np.broadcast_to(ph, U.shape); z = b.pt(U, H)[..., 2]; return b.pt(U, H, off + (boot_relief(b, U, H, z) if fine else .0030 * ss(.36, .385, z) + .0030 * ss(.0190, .0150, z) * (U > .5)))
def build_boot(k, fine):
    b = BTS[k]; ph = np.linspace(-PI, PI, 220 if fine else 12, endpoint=False) + (0 if fine else 0); us = np.linspace(0, 1, 420) if fine else np.array([0, .055, .13, .24, .36, .48, .56, .625, .685, .735, .80, .87, .94, 1.]); q = boot(b, us, ph, .0, fine); top = boot(b, us[:1], ph, -.0090, False); v, f = grid(np.concatenate([top + [0, 0, -.018], top, q] if fine else [top + [0, 0, -.010], q]), cap1=True); return v, outward(v, f)
BTS = {k: Boot(k, sx) for k, sx in (('L', 1), ('R', -1))}
def zpt(b, z, ph, off): return b.pt(b.u(z), ph, off)
def fur(k, fine):
    """thick pale fur: a roll round the leg below the knee, closed behind over the lacing, and fat tufts with separate tips"""
    b = BTS[k]; L_ = 1 if k == 'L' else -1; rn = np.random.RandomState(5 if k == 'L' else 8); lean = un(b.kn - b.an) * [1, 1, 0]
    def at(z, ph, o): z, ph, o = np.broadcast_arrays(np.asarray(z, float), ph, o); return b.pt(b.u(np.minimum(z, ZTOP - .001)), ph, o) + np.maximum(z - ZTOP + .001, 0)[..., None] * (np.array([0, 0, 1.]) + lean)
    S = 900 if fine else 10; a = np.linspace(-PI, PI, S, endpoint=False); bk = ss(2.0, 2.9, np.abs(a)); pr = [(.388, -.002), (.384, .0060), (.386, .0110), (.394, .0160), (.404, .0190), (.417, .0202), (.430, .0200), (.442, .0170), (.453, .0130), (.462, .0080), (.468, .0040), (.474, .0), (.0, .0), (.0, .0)] if fine else [(.386, -.002), (.400, .0180), (.438, .0185), (.464, .0070), (.474, .0)]; rows = [at(.414 + (z - .414) * (1 - .45 * bk), a, .001 + (o - .001) * (1 - .55 * bk) + (.0018 * np.sin(a * 23 + z * 90) + .001 * np.sin(a * 47 + z * 160) + .0009 * np.sin(a * 141 + 6 * np.sin(a * 9 + z * 60)) + .0006 * np.sin(a * 233 + 5 * np.sin(a * 13 - z * 80)) if fine and o > .01 else 0)) for z, o in pr]
    q_ = at(.474, a, 0.); c_, n_ = BODY.near(q_, .2)[2:5:2]; rows[-1 if not fine else -3] = c_ - un(n_) * .0040      # the upper rim closes on the skin
    if fine: rows = rows[:-2]
    v, f = grid(np.array(rows)); P_ = [(v, outward(v, f))]; n = 9
    for i in range(n):
        c = (i - (n - 1) / 2) / ((n - 1) / 2) * 2.12 + rn.uniform(-.06, .06); hi = i % 2; side_ = abs(c) / 2.12; z1 = (.482 if hi else .472) - .022 * side_ ** 2 + rn.uniform(-.004, .004); of = (.0110 if hi else .0200) - .003 * side_; tw = rn.uniform(-.10, .10); z = np.array([.392, .412, .442, .466 - (.010 if not hi else 0), z1]); p = c + tw * np.linspace(0, 1, 5) ** 1.5; o = np.array([.004, .0140, .0195, .0215, of]) * (1 if not hi else .92); C = at(z, p, o); w = .5 * np.linalg.norm(at(.43, c + .28, .015) - at(.43, c - .28, .015)) * (1.42 if hi else 1.30)
        if fine: t = np.linspace(0, 1, 60); C = spline(C, 60)
        else: t = np.array([0, .30, .66, 1.]); C = spline(C, 34)[[0, 10, 22, 33]]
        W = w * np.interp(t, [0, .3, .62, .85, 1], [.70, 1.0, 1.0, .72, .16]); H = .0145 * np.interp(t, [0, .3, .7, 1], [.5, 1, .85, .10]); T = un(np.gradient(C, axis=0)); N = un(at(.43, c, .03) - at(.43, c, .0)); N = un(N[None] - T * (T @ N)[:, None]); B = np.cross(T, N)
        if fine:
            NX = 240; x = np.linspace(-1, 1, NX); q = x[None] + .06 * np.sin(5 * t[:, None] + i) * (1 - x[None] ** 2); g = .82 + .20 * np.sin(q * 9 + i) + .12 * np.sin(q * 21 + 2 * i + 2 * t[:, None]) + .10 * np.sin(q * 47 + i + 2.5 * np.sin(4 * t[:, None] + 3 * q)) + .08 * np.sin(q * 90 + 3 * np.sin(5 * t[:, None] + 5 * q + i)) + .05 * np.sin(q * 160 + 2 * np.sin(7 * t[:, None] + 4 * q)); top = (1 - np.abs(x[None]) ** 2.2) * H[:, None] * g; X_ = np.r_[x, x[::-1][1:-1:30]]; y = np.concatenate([top, np.repeat(-H[:, None] * .35, len(X_) - NX, 1)], 1); x = X_
            for j in range(46):                                # fine strands in small bunches over the tuft, each with its own tip
                c0_ = rn.uniform(-.92, .92); t0 = rn.uniform(-.05, .62); t1 = min(t0 + rn.uniform(.30, .55), 1.06); q = np.linspace(t0, t1, 16); qq = np.clip(q, 0, 1); bow = rn.uniform(-.14, .14); xs = c0_ + bow * ((q - t0) / (t1 - t0)) ** 2 + .03 * np.sin(q * 14 + j); ip = lambda A: np.stack([np.interp(qq, t, A[:, m]) for m in range(3)], 1); Wi, Hi = np.interp(qq, t, W), np.interp(qq, t, H); lay = (1 - np.minimum(np.abs(xs), 1) ** 2.2) * Hi * .92 + .0010 + .0016 * np.sin(np.linspace(0, PI, 16)) + np.linspace(0, 1, 16) ** 2 * .0016; ct = ip(C) + ip(B) * (xs * Wi)[:, None] + ip(N) * lay[:, None] + (ip(T) * np.maximum(q - 1, 0)[:, None] * .05); wd = rn.uniform(.0016, .0034) * np.interp(np.linspace(0, 1, 16), [0, .25, .6, 1], [.5, 1, .8, .06]); y1 = np.linspace(-1, 1, 9); rl = (1 - y1 ** 2) * .9 + .22 * np.sin(y1 * 10 + j)
                P_.append((lambda vf: (vf[0], outward(*vf)))(grid(np.concatenate([ct[:, None] + (y1[None] * wd[:, None])[..., None] * ip(B)[:, None] + (rl[None] * wd[:, None])[..., None] * ip(N)[:, None], ct[:, None] - (ip(N) * wd[:, None] * .5)[:, None]], 1), cap0=False, cap1=True)))
        else: x = np.array([-1, -.30, .45, 1.]); y = np.array([0, 1., .9, 0])[None] * H[:, None]
        v, f = grid(C[:, None] + (x[None] * W[:, None])[..., None] * B[:, None] + y[..., None] * N[:, None], cap0=False, cap1=True); P_.append((v, outward(v, f)))
    if fine:                                                   # strands that lean in over the upper rim, all round
        for j in range(420):
            p0 = rn.uniform(-PI, PI); k_ = float(ss(2.0, 2.9, abs(p0))); q = np.linspace(rn.uniform(0, .45), rn.uniform(.8, 1.), 14); z_ = np.interp(q, [0, .35, .7, 1], [.418, .446, .466, .478]); o_ = np.interp(q, [0, .35, .7, 1], [.0212, .0190, .0105, .0030]); ct = at(.414 + (z_ - .414) * (1 - .45 * k_), p0 + rn.uniform(-.10, .10) * q, .001 + (o_ - .001) * (1 - .55 * k_)); T = un(np.gradient(ct, axis=0)); N = un(at(.44, p0, .03) - at(.44, p0, .0)) + [0, 0, .8]; N = un(N[None] - T * (T @ N)[:, None]); B = np.cross(T, N); wd = rn.uniform(.0016, .0032) * np.interp(np.linspace(0, 1, 14), [0, .25, .6, 1], [.5, 1, .8, .06]); y1 = np.linspace(-1, 1, 9); rl = (1 - y1 ** 2) * .9 + .22 * np.sin(y1 * 10 + j)
            P_.append((lambda vf: (vf[0], outward(*vf)))(grid(np.concatenate([ct[:, None] + (y1[None] * wd[:, None])[..., None] * B[:, None] + (rl[None] * wd[:, None])[..., None] * N[:, None], ct[:, None] - (N * wd[:, None] * .5)[:, None]], 1), cap0=False, cap1=True)))
    return join(P_)
def claws(k, fine):
    b = BTS[k]; o = []
    for p in (-.62, .62):
        q = np.array([zpt(b, .372, p, .0065), zpt(b, .352, p * .98, .0135), zpt(b, .330, p * .95, .0140), zpt(b, .306, p * .92, .0095)]); c = spline(q, 24 if fine else 4); r = np.interp(np.linspace(0, 1, len(c)), [0, .25, .7, 1], [.0062, .0070, .0044, .0008]); o.append(tube(c, r, 16 if fine else 4, b.fw))
    return join(o)
def footband(k, fine):
    """the small blue-steel strap over the instep"""
    b = BTS[k]; ph = np.linspace(-1.75, 1.75, 90 if fine else 9); w = np.linspace(-1, 1, 14 if fine else 2); u0 = b.uf(.103); U = u0 + w[:, None] * .017 + 0 * ph[None]; O = b.pt(U, np.broadcast_to(ph, U.shape), .0055 - (.0016 * np.abs(w[:, None]) ** 6 if fine else 0)); I = b.pt(U, np.broadcast_to(ph, U.shape), -.0015); return slab(O, I)
def buckles(k, fine):
    """the gold buckle of the instep strap, outside, and a stud at its other end"""
    b = BTS[k]; o = []
    for p, r in ((1.62, .0140), (-1.62, .0125)): q = b.pt(np.array([b.uf(.103)]), np.array([p]), .0040)[0]; e = b.pt(np.array([b.uf(.103)]), np.array([p]), .0140)[0]; o.append(dome(q, un(e - q), r, .0058, fine, 5 if r > .01 else 4, .78, up=b.fw))
    return join(o)
# ---------------------------------------------------------------- scabbard, short sheath, sword (built along its own axis)
def frame_of(p0, p1, side): z = un(p1 - p0); x = un(np.asarray(side, float) - z * (z @ np.asarray(side, float))); return np.stack([x, np.cross(z, x), z], 0)
def prism(p0, p1, side, prof, S, rel=None):
    """rings along an axis: prof rows (way in metres, half width along side, half thickness)"""
    F = frame_of(p0, p1, side); a = np.linspace(0, TW, S, endpoint=False) + (PI / S if S < 12 else 0); rows = [p0 + s * F[2] + (np.cos(a) * w)[:, None] * F[0] + (np.sin(a) * t)[:, None] * F[1] for s, w, t in prof]; v, f = grid(np.array(rows), cap0=True, cap1=True); return v, outward(v, f)
SC0, SC1 = np.array([.174, .052, 1.022]), np.array([.104, .247, .300]); SCW = (.55, -1, 0); SH0, SH1 = np.array([-.170, .010, .968]), np.array([-.128, .118, .700])
def scabbard(fine):
    L = np.linalg.norm(SC1 - SC0); s = np.linspace(.02, L - .05, 60) if fine else np.array([.02, .33 * L, .66 * L, L - .06]); wd = lambda x: np.interp(x, [0, L], [.0310, .0250]); th = lambda x: np.interp(x, [0, L], [.0115, .0095]); S = 40 if fine else 7
    body = prism(SC0, SC1, SCW, [(x, wd(x) - (.0008 * (math.sin(x * 420) > .97) if fine else 0), th(x)) for x in s], S); G = []
    def band(c, h, o): pr = [(c - h, wd(c), th(c)), (c - h, wd(c) + o * .7, th(c) + o * .7), (c - h * .7, wd(c) + o, th(c) + o), (c + h * .7, wd(c) + o, th(c) + o), (c + h, wd(c) + o * .7, th(c) + o * .7), (c + h, wd(c), th(c))] if fine else [(c - h, wd(c) + o * .2, th(c) + o * .2), (c - h * .8, wd(c) + o, th(c) + o), (c + h * .8, wd(c) + o, th(c) + o), (c + h, wd(c) + o * .2, th(c) + o * .2)]; return prism(SC0, SC1, SCW, pr, S)
    G = [band(.032, .030, .0060), band(.215, .013, .0048), band(.500, .013, .0048)]; c = L - .062; n = 14 if fine else 3; G.append(prism(SC0, SC1, SCW, [(c, wd(c) + .001, th(c) + .001), (c + .003, wd(c) + .0050, th(c) + .0050)] + [(c + .065 * q, (wd(c) + .0052) * (1 - q ** 3) ** .5 + .002, (th(c) + .0048) * (1 - q ** 3) ** .5 + .002) for q in np.linspace(.2, .97, n)], S))
    F = frame_of(SC0, SC1, SCW); o_ = F[1] * np.sign(F[1] @ np.array([1., 0, 0])); st = dome(SC0 + F[2] * .120 + o_ * (th(.12) - .001), o_, .0105, .0065, fine, 6, 1.6, up=F[0]); return body, join(G), st
def sheath(fine):
    L = np.linalg.norm(SH1 - SH0); S = 32 if fine else 6; body = prism(SH0, SH1, (-.3, -1, 0), [(x, w, t) for x, w, t in ((.01, .0190, .0125), (.33 * L, .0165, .0112), (.7 * L, .0140, .0100), (.95 * L, .0118, .0088), (L, .0070, .0055))], S); g = prism(SH0, SH1, (-.3, -1, 0), [(-.012, .0165, .0110), (-.010, .0250, .0165), (.016, .0240, .0160), (.024, .0190, .0130)], S); F = frame_of(SH0, SH1, (-.3, -1, 0)); o_ = F[1] * np.sign(F[1] @ np.array([-1., 0, 0]))
    wing = [tube(np.array([SH0 + F[2] * .004 + F[0] * q * .016, SH0 + F[2] * .004 + F[0] * q * .022, SH0 + F[2] * .004 + F[0] * q * .028]), np.array([.0085, .0080, .0055]), 14 if fine else 4, F[1]) for q in (1, -1)]; return body, join([g] + wing), dome(SH0 + F[2] * .003 + o_ * .0155, o_, .0100, .0060, fine, 6, up=F[0])
BL_, BW_, BT_ = .735, .0290, .0058                              # blade length, half width, half thickness; grip .105 behind the guard
def sword(fine):
    """grip along z: the origin in the middle of the grip, +z to the point, x across the blade"""
    zg = .062; n = 60 if fine else 5; zz = np.r_[np.linspace(zg, zg + BL_ - .085, n), zg + BL_ - .035, zg + BL_ - .012]; w = np.interp(zz, [zg, zg + .1, zg + BL_ - .085, zg + BL_ - .035, zg + BL_ - .012], [BW_, BW_ * .96, BW_ * .88, BW_ * .50, BW_ * .17]); prof = np.array([(1, 0), (.42, .72), (.16, .80), (0, .52), (-.16, .80), (-.42, .72)]) if fine else np.array([(1, 0), (.0, 1.)]); pr = np.vstack([prof, -prof[:1] * [1, 0] if False else [(-1, 0)], prof[1:][::-1] * [1, -1]]); rows = [np.c_[pr[:, 0] * w_, pr[:, 1] * BT_ * min(1, w_ / BW_ + .15), np.full(len(pr), z)] for z, w_ in zip(zz, w)]; v, f = grid(np.array(rows), cap0=True, cap1=True); v[-1] = [0, 0, zg + BL_]; blade = (v, outward(v, f)); G = []
    def leaf(ax, up, L, W, T, z0, bend):
        """one pointed leaf of the guard"""
        t = np.linspace(0, 1, 26) if fine else np.array([.12, .45, 1.]); c = np.array([ax * L * q + up * bend * q * q for q in t]) + [0, 0, z0]; wd = W * np.interp(t, [0, .42, .75, 1], [.55, 1, .62, .04]); th = T * np.interp(t, [0, .5, 1], [1, .8, .15]); s = un(np.cross(ax, [0, 1., 0])); d = np.array([0, 1., 0]); a = np.linspace(0, TW, 20 if fine else 4, endpoint=False); vein = (lambda q: 1 + .22 * np.cos(q * 6)) if fine else (lambda q: 1 + 0 * q); rows = [c[i] + (np.cos(a) * wd[i])[:, None] * s + (np.sin(a) * th[i] * vein(a))[:, None] * d for i in range(len(t))]; v, f = grid(np.array(rows), cap0=True, cap1=True); return v, outward(v, f)
    X, Y_, Z = np.eye(3)                                       # a dense rosette of curved leaves round the stone: long ones outwards, short ones back over the fist, four in front of and behind the plane
    for s in (1, -1):
        for g_, L, W, y, bd in ((20, .078, .0150, .10, .010), (47, .104, .0170, -.10, .018), (74, .092, .0165, .12, -.012), (101, .080, .0150, -.10, -.016), (126, .056, .0125, .10, -.012)): r_ = math.radians(g_); ax = un(X * s * math.sin(r_) + Z * math.cos(r_) + Y_ * y * s); up = un(np.cross(ax, Y_)) * s; G.append(leaf(ax, up, L, W, .0070, .054, -bd))
        for q in (1, -1): r_ = math.radians(38 * q); ax = un(X * math.sin(r_) + Z * math.cos(r_) + Y_ * s * .75); G.append(leaf(ax, Z, .058, .0135, .0065, .052, .010))
    a = np.linspace(0, TW, 36 if fine else 8, endpoint=False); hub = [(.034, .012, .010), (.040, .021, .014), (.055, .024, .0155), (.070, .019, .0125), (.082, .0075, .0068)]; v, f = grid(np.array([np.c_[np.cos(a) * w_, np.sin(a) * t_, np.full(len(a), z)] for z, w_, t_ in hub]), cap0=True, cap1=True); G.append((v, outward(v, f))); pm = [(-.050, .0095, .0095), (-.056, .016, .015), (-.070, .0215, .0190), (-.086, .0170, .0155), (-.094, .0060, .0060)]; v, f = grid(np.array([np.c_[np.cos(a) * w_, np.sin(a) * t_, np.full(len(a), z)] for z, w_, t_ in pm]), cap0=True, cap1=True); G.append((v, outward(v, f)))
    st = join([dome(np.array([0, s * .0145, .055]), [0, s, 0], .0125, .0060, fine, 7, up=(0, 0, 1)) for s in (1, -1)]); zz = np.linspace(-.054, .036, 90 if fine else 3); r = .0128 + (.0011 * np.abs(np.sin(zz * 330)) if fine else 0 * zz); a = np.linspace(0, TW, 28 if fine else 7, endpoint=False); v, f = grid(np.array([np.c_[np.cos(a) * q, np.sin(a) * q * .86, np.full(len(a), z)] for z, q in zip(zz, r)])); return {'Blade': blade, 'Guard': join(G), 'GuardStone': st, 'Grip': (v, outward(v, f))}
# ----------------------------------------------------------------
def label(n, v):
    """gold rims, stones and bare skin inside a part: positive where the second colour lies, metres or a share; None: one colour"""
    b = n.split('.')[0]
    if b == 'Cuirass': a = np.arctan2(v[:, 0], -(v[:, 1] - np.interp(v[:, 2], TR.z, TR.yc))); lo, hi = C_BOT(a), C_TOP(a); return np.maximum(.0086 - np.minimum(v[:, 2] - lo, hi - v[:, 2]), .0082 - np.abs(wrap_(a - PI)) * .085), GOLD
    if b == 'Belt': a = np.arctan2(v[:, 0], -(v[:, 1] - np.interp(v[:, 2], TR.z, TR.yc))); y = v[:, 2] - B_Z(a); t = a / TW * 15; return .0088 - np.hypot((t - np.round(t)) / 15 * TW * .11, y), STONE
    if b == 'Boot': k = BTS[n[-1]]; d = v - k.org(v[:, 2]); ph = np.arctan2(d @ k.sd, d @ k.fw); return np.where(v[:, 2] > .13, gaps(ph, v[:, 2]) - .12, -1) * .01, SKN
def build(fine):
    m = Mesh(); A = lambda n, q, c: m.add(n, *q, c); A('Cuirass', build_cuirass(fine), STEEL); [A(n, q, STONE) for n, q in studs(fine).items()]
    if fine: A('Hooks', hooks(True), GOLD)
    for k in 'LR': A('Pad.' + k, build_pad(k, fine), STEEL)
    A('Choker', choker(fine), STEEL); A('ChokerStone', choker_stone(fine), STONE); A('Circlet', circlet(fine), GOLD); A('CircletStones', circlet_stones(fine), (.45, .72, .74)); A('Belt', build_belt(fine), GOLD); A('Buckle', buckle(fine), STONE); A('HipStrap', strap(fine), RED); A('FlapF', build_flap(True, fine), SCALE); A('FlapB', build_flap(False, fine), SCALE); A('FlapF.rim', rim_scales(True, fine), SCALE); A('FlapB.rim', rim_scales(False, fine), SCALE); A('ArmRing', armring(fine), GOLD); A('Cord', cord(fine), GOLD)
    for k in 'LR': A('Boot.' + k, build_boot(k, fine), BOOT); A('Fur.' + k, fur(k, fine), FUR); A('Claws.' + k, claws(k, fine), GOLD); A('FootBand.' + k, footband(k, fine), STEEL); A('Buckles.' + k, buckles(k, fine), GOLD)
    b, g, s = scabbard(fine); A('Scabbard', b, RED); A('ScabbardGold', g, GOLD); A('ScabbardStone', s, STONE); b, g, s = sheath(fine); A('Sheath', b, RED); A('SheathGold', g, GOLD); A('SheathStone', s, STONE); return m
def brief(p):
    """the closed piece under the scale flaps: positive inside, metres. It lies on the skin."""
    x, z = np.abs(p[:, 0]), p[:, 2]; hi = np.interp(z, [.78, .815, .84, .87, .90, .94, .985], [-.02, .020, .034, .058, .078, .098, .118]); bk = np.interp(z, [.78, .815, .84, .87, .90, .94, 1.0, 1.05], [-.02, .022, .052, .086, .104, .114, .112, .10]); w = ss(-.03, .03, p[:, 1]); return np.minimum(hi * (1 - w) + bk * w - x, .985 * (1 - w) + 1.045 * w - z)
def muscle(v, a):
    """an athlete's muscles on the detailed skin, metres outwards: belly, thighs, upper arms"""
    x, z = np.abs(v[:, 0]), v[:, 2]; G = lambda d, w: np.exp(-(d / w) ** 2); fr = v[:, 1] < np.interp(z, TR.z, TR.yc); tr_ = a[:, 0] < .5; o = 0 * z
    b = ss(1.010, 1.045, z) * ss(1.175, 1.145, z) * fr * tr_; e = np.interp(z, [1.0, 1.06, 1.15], [.040, .048, .054]); o = o + b * (-.0015 * G(x, .0085) - .0021 * G(x - e, .0130) + .0014 * G(x - e * .5, .017) - ss(e, e - .022, x) * (.0006 * G(z - 1.066, .0085) + .0007 * G(z - 1.108, .0085)) + .0014 * G(x - e - .032, .018))
    o = o - .0022 * G(v[:, 0], .010) * ss(1.02, 1.05, z) * ss(1.22, 1.17, z) * ~fr * tr_ + .0014 * G(x - .032, .016) * ss(1.02, 1.05, z) * ss(1.20, 1.15, z) * ~fr * tr_
    for k, sg in (('L', 1), ('R', -1)):
        h, n = J['upperleg01.' + k], J['lowerleg01.' + k]; t = np.clip((h[2] - z) / (h[2] - n[2]), 0, 1.3); c = h + t[:, None] * (n - h); ph = np.degrees(np.arctan2((v[:, 0] - c[:, 0]) * sg, -(v[:, 1] - c[:, 1]))); m = (a[:, 2] > .4) * (v[:, 0] * sg > 0) * ss(.16, .32, t) * ss(1.02, .92, t); D = lambda p0: (ph - p0 + 180) % 360 - 180
        o = o + m * (.0030 * G(t - .84, .085) * G(D(-38), 24) + .0022 * G(t - .74, .13) * G(D(42), 26) - .0022 * G(D(-14 - 10 * t), 9) * ss(.45, .72, t) - .0020 * G(D(20 + 4 * t), 9) * ss(.40, .70, t) + .0016 * G(D(3), 15) * ss(.25, .5, t) - .0026 * G(D(88), 12) * ss(.25, .45, t) - .0020 * G(D(-92), 13) * ss(.35, .55, t) + .0018 * G(D(130), 26) + .0016 * G(D(-140), 26))
        A = ARM[k]; q, _, _ = A.local(v); s0 = J['upperarm01.' + k]; e0 = J['lowerarm01.' + k]; ax = un(e0 - s0); u = (v - s0) @ ax / np.linalg.norm(e0 - s0); rd = un(v - s0 - ((v - s0) @ ax)[:, None] * ax); fw = un(np.array([0, -1., 0]) - ax * (ax @ np.array([0, -1., 0]))); ot = np.cross(ax, fw) * 1.; ot = ot * np.sign(ot[0] * sg); an = np.degrees(np.arctan2(rd @ ot, rd @ fw)); m = (a[:, 0] > .5) * (v[:, 0] * sg > .1) * ss(.10, .28, u) * ss(1.0, .88, u); E = lambda p0: (an - p0 + 180) % 360 - 180
        o = o + m * (.0026 * G(u - .62, .20) * G(E(5), 38) - .0024 * G(E(82), 14) * ss(.30, .50, u) - .0022 * G(E(-85), 14) * ss(.30, .5, u) + .0020 * G(u - .50, .20) * G(E(165), 36) - .0022 * G(u - .44, .045) * G(E(70), 55))
    return o
if __name__ == '__main__':
    m = build(True); s = sword(True); w = Mesh(); [w.add(n, *q, {'Blade': BLADE, 'Grip': (.20, .10, .08), 'GuardStone': STONE}.get(n, GOLD)) for n, q in s.items()]; w.save(P / 'work/sword_fine.npz')
    def split(n):                                              # a part in two colours, cut along the line
        v, f, c = m.p.pop(n); f = tri(f); d, c2 = label(n, v)
        for sg, nm, cl in ((-1, n, c), (1, n.split('.')[0] + '_2.' + (n[-1] if '.' in n else ''), c2)): q = clip(v, f, d * sg); m.add(nm, q[0], q[1], cl)
    U_ = np.linspace(0, 1, 90); S__ = np.linspace(0, 1, 110)
    for n in ('Cuirass', 'Belt', 'Boot.L', 'Boot.R'): split(n)
    for k in 'LR': v, f, c = m.p.pop('Pad.' + k); f = np.asarray(f); u, q = np.meshgrid(U_, S__, indexing='ij'); g = np.minimum(np.minimum(q, 1 - q) * .19, np.minimum(u, 1 - u) * .165 + (u < .3) * .006); g = np.r_[g.ravel(), g.ravel() * 0 + (g.ravel() < .012) * 0 + 1.]; e = g[f].min(1) < .0112; e |= (np.abs(np.r_[u.ravel(), 9 + u.ravel()][f].mean(1) - .56) * .165 < .0026); m.add('Pad.' + k, v, f[~e], c); m.add('Pad_2.' + k, v, f[e], GOLD)
    v, f, a = cc(bv, bf, 1, ba); f = tri(np.asarray(f)); d = brief(v); v = v + vnorm(v, f) * muscle(v, a)[:, None]; v = v + vnorm(v, f) * (.0022 * ss(-.001, .002, d) * (a[:, 0] < .5))[:, None]; n = vnorm(v, f); gl = np.full(len(v), -1.); v0 = v.copy()
    for k, sg in (('L', 1), ('R', -1)):                        # gloves: the arm itself, lifted, with folds and cord
        A = ARM[k]; i = np.flatnonzero((a[:, 0] > .3) & (v[:, 0] * sg > .10)); x, an, r = A.local(v[i]); o = arm_relief(k, x, an); on = ss(-.016, -.008, x - GL[k]); hand = ss(A.Lw + .015, A.Lw - .01, x); v[i] += n[i] * ((glove_off(k, x) + o * hand) * on)[:, None]; gl[i] = x - GL[k]
    an = np.arctan2(v[:, 0], -(v[:, 1] - np.interp(v[:, 2], TR.z, TR.yc))); tr_ = a[:, 0] < .55; hid = np.where(tr_ & (np.abs(v[:, 0]) < .175), np.minimum(v[:, 2] - C_BOT(an) - .010, C_TOP(an) - .012 - v[:, 2]), -1.)      # what the breast pieces hide is not there at all
    nk = np.where(a[:, 0] < .5, v[:, 2] - NC[2] - (v[:, 1] - NC[1]) * math.tan(_nt), -1.); lg = np.where((a[:, 2] > .5), .395 - v[:, 2], -1.); base = np.minimum(np.minimum(-hid, -nk), -lg); br = brief(v)
    for nm, w_, d, cl in (('Body', v0, np.minimum(np.minimum(base, -br), .006 - gl), SKN), ('Brief', v, np.minimum(base, br), (.16, .22, .32)), ('Gloves', v, gl, GLOVE)): q = clip(w_, f, np.where(np.isfinite(d), d, -1)); m.add(nm, q[0], q[1], cl)
    for n, q in Mesh.load(P / 'work/head.npz').p.items():
        if n.startswith('Arm'): continue
        v, f = q[0], tri(np.asarray(q[1])) if isinstance(q[1], np.ndarray) else tri(q[1])
        if n == 'Skin': v, f = clip(v, f, v[:, 2] - NC[2] - (v[:, 1] - NC[1]) * math.tan(_nt) + .001)
        m.add('Head' if n == 'Skin' else n, v, f, q[2])
    m.save(P / 'work/suit.npz'); print({n: len(q[1]) for n, q in m.p.items()})
