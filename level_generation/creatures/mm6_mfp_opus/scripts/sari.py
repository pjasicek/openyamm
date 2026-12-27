"""Step 1d: the sari. Skirt: one cloth wound round hips and legs, its outer edge in front with a hanging corner, the inner end lying under it. Waistband: gathered cloth rolled round the waist.
Sash: a closed sling of cloth from the right hip over belly and left shoulder and down the back again, pulled taut over body, blouse and skirt. Functions of cloth coordinates, so that detail,
game mesh and pattern share them. Writes work/sari.npz."""
from base import *
from scipy.ndimage import gaussian_filter1d
VIOLET = (.62, .16, .50); TW = 2 * PI
# --- skirt
_z = np.linspace(.20, .96, 39); _K = lambda *q: gaussian_filter1d(np.interp(_z, *zip(*sorted(q))), 1.6, mode='nearest')
RX = gaussian_filter1d_ = None
def yc(z): z = np.asarray(z, float); return map_coordinates(YC, [np.clip((np.atleast_1d(z) - _z[0]) / (_z[1] - _z[0]), 0, len(_z) - 1)], order=3, mode="nearest").reshape(z.shape)
def _body_hull(z, S=180):
    """outline of trunk or both legs as radius of its convex hull round (0, YC)"""
    m = (np.abs(bv[:, 2] - z) < .010) & (ba[:, 0] < .3); p = bv[m][:, :2]; from scipy.spatial import ConvexHull
    h = p[ConvexHull(p).vertices] - [0, float(yc(z))]; a = np.linspace(0, TW, S, endpoint=False); d = np.stack([np.sin(a), -np.cos(a)], 1); r = np.full(S, 1.)
    for i in range(len(h)):
        u, w = h[i], h[(i + 1) % len(h)]; nn = np.array([w[1] - u[1], u[0] - w[0]]); den = d @ nn; r = np.where(den > 1e-9, np.minimum(r, (nn @ u) / np.where(den > 1e-9, den, 1)), r)
    return r
YC = _K((.2, -.022), (.45, -.026), (.70, -.024), (.86, -.016), (.93, -.028), (.96, -.034))
HX = _K((.2, .1475), (.40, .1475), (.60, .1490), (.80, .1500), (.87, .146), (.92, .133), (.96, .119)); HYF = _K((.2, .085), (.45, .085), (.70, .090), (.86, .099), (.96, .097)); HYB = _K((.2, .087), (.45, .085), (.68, .089), (.82, .100), (.88, .093), (.96, .068))
_A = np.linspace(0, TW, 180, endpoint=False)
def _base():
    R = np.zeros((len(_z), 180))
    for i, z in enumerate(_z):
        s, c = np.abs(np.sin(_A)), np.cos(_A); hy = np.where(c > 0, HYF[i], HYB[i]); e = 2.5; R[i] = ((s / HX[i]) ** e + (np.abs(c) / hy) ** e) ** (-1 / e)
        R[i] = np.maximum(R[i], _body_hull(z) + .0045)
    R = gaussian_filter(R, (1.2, 2.5), mode=('nearest', 'wrap')); c = np.cos(_A) > 0
    H = np.array([_body_hull(z) for z in _z]); H = np.maximum(H, np.maximum(np.roll(H, 1, 0), np.roll(H, -1, 0))) + .0085 * ss(.93, .86, _z)[:, None]; H[0] = H[1]
    for _ in range(4): R = gaussian_filter(np.maximum(R, H), (.8, 2.), mode=('nearest', 'wrap'))
    g = .0060 * np.exp(-(wrap_(_A) / .26) ** 2)[None] * ss(.78, .64, _z)[:, None] * ss(.24, .40, _z)[:, None]; return np.maximum(R, H - .002) - g          # a shallow hollow between the thighs
RB = _base()
from scipy.ndimage import spline_filter
_RS = spline_filter(np.pad(np.pad(RB, ((3, 3), (0, 0)), mode='reflect', reflect_type='odd'), ((0, 0), (6, 6)), mode='wrap'))
def rad(a, z): return map_coordinates(_RS, [np.clip((np.asarray(z) - _z[0]) / (_z[1] - _z[0]), 0, len(_z) - 1) + 3, (np.asarray(a) % TW) / TW * 180 + 6], order=3, prefilter=False)
ZT = .938                                                              # top row, hidden under the band
def ae(z): return np.radians(21 + 12 * ss(1.0, .18, z))       # angle of the outer edge in front
UE = TW + 1.15                                                          # the cloth ends that far under its own edge
def hem(u):
    """height of the lower edge along the cloth: corner at u = 0, level from her right leg on"""
    return np.where(u < 0, .232, .232 + .072 * ss(-.35, 1.30, u) / 1. - .072 * ss(-.35, 1.30, 0) * (1 - ss(0, 1.3, u))) + .003 * np.sin(3 * u + 1) * ss(1.2, 2., u)
# the gathered pleats: crest (place along the cloth), way to the trough on its steep side, height at the hip, on the thigh and at the hem (mm), height where it begins
PLEAT = [(.17, .11, 0, 6.5, 11., .76), (.50, .12, 6.0, 11., 10., .90), (.83, .12, 9.5, 12., 9.0, .91), (1.16, .12, 11., 11.5, 10., .92), (1.48, .11, 11., 10., 9.0, .92), (1.80, .11, 10., 7.5, 10., .92),
         (2.28, .14, 0, 7.0, 11., .82), (2.76, .15, 0, 5.0, 9.5, .72), (3.24, .15, 0, 7.5, 12., .78), (3.72, .15, 0, 5.0, 10., .68), (4.20, .15, 0, 7.0, 11., .76), (4.68, .15, 0, 5.5, 10., .70), (5.14, .14, 0, 7.5, 11., .82), (5.58, .13, 0, 5.5, 9.0, .72), (5.98, .12, 0, 4.5, 7.0, .68)]
GATH = .46
def gather(q, z): return GATH * ss(.56, .91, z) * np.sin(PI * np.clip(np.asarray(q, float) / 2.10, 0, 1)) ** 1.2      # towards the right hip the pleats of the front run together
def along(q, z): return q + gather(q, z)
def pleatq(u, z):
    """the pleat coordinate at a place u of the cloth: along(q, z) = u"""
    q = np.array(np.broadcast_to(u, np.broadcast(u, z).shape), float)
    for _ in range(24): q = q + .7 * (u - along(q, z))
    return q
def sfold(u, z):
    """relief of the hanging cloth, metres: pleats gathered at the right hip that fan out over the thighs, each steep on one side; longer drapes to the hem behind; tight pulls between the legs; soft folds at the free edge"""
    u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); q = pleatq(u, z); a = ae(z) - u; w = wrap_(a); h = np.zeros(u.shape)
    C_ = [p[0] for p in PLEAT]
    for i, (c, st, h0, h1, h2, zb) in enumerate(PLEAT):
        prev = C_[i - 1] + PLEAT[i - 1][1] if i else -.12; d = q - c; hh = (h0 * ss(.66, .86, z) + h1 * (1 - ss(.66, .86, z)) * ss(.36, .58, z) + h2 * (1 - ss(.36, .58, z))) * ss(zb, zb - (.03 if h0 else .16), z); s = np.where(d < 0, np.clip(1 + d / (c - prev), 0, 1), np.clip(1 - d / st, 0, 1)); s = np.where(d < 0, s ** 1.25, s * s * (3 - 2 * s) * .6 + s * .4); h = h + hh * 1e-3 * s
    h = h - .0045 * ss(.93, .70, z)                              # crests stand out, troughs lie closer than the plain cloth
    for a0, a1, z0, z1, hh, wd in ((70, 24, .845, .755, 3.2, .010), (74, 14, .800, .690, 3.6, .011), (64, 6, .735, .640, 3.2, .011), (262, 214, .85, .72, 3.6, .013), (258, 196, .80, .62, 3.6, .014), (118, 150, .84, .70, 3.0, .013), (-40, 22, .705, .672, 3.0, .009), (28, -26, .650, .618, 2.8, .009), (-34, 18, .590, .566, 2.2, .009), (150, 208, .74, .715, 2.6, .010), (205, 160, .70, .672, 2.2, .010), (155, 200, .50, .482, 2.4, .010), (208, 166, .455, .440, 2.0, .009)):      # tight across the thighs and between the legs, front and back
        p0, p1 = np.array([math.radians(a0) * .13, z0]), np.array([math.radians(a1) * .13, z1]); e = p1 - p0; w2 = np.asarray(w) % TW if a0 > 100 else w; q0, q1 = w2 * .13 - p0[0], z - p0[1]; t = np.clip((q0 * e[0] + q1 * e[1]) / (e @ e), 0, 1); sag = .012 * np.sin(PI * t); d = np.hypot(q0 - t * e[0], q1 - t * e[1] + sag); h = h + hh * 1e-3 * np.sin(PI * np.clip(t * .9 + .05, 0, 1)) * (np.exp(-(d / wd) ** 2) - .3 * np.exp(-((d - 1.7 * wd) / wd) ** 2))
    h = h + .0011 * np.sin(q * 41 + 3 * np.sin(z * 9)) * ss(.72, .90, z) * ss(.3, .6, q) * ss(2.1, 1.8, q)      # small gathers between the pleats at the hip
    un_ = u > TW + .02; h = np.where(un_, h * .3 - .001, h); return h * ss(.922, .884, z)
def skirt(u, z, off=0., fold=1.):
    """u: angle along the cloth from its outer edge towards her right; z height. The outer end lies on top of the inner one."""
    u, z, off = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float), off); a = ae(z) - u; lay = (.0044 * ss(.85, .10, u) - .0040 * ss(TW - .35, TW + .02, u)) * ss(.94, .88, z); r = rad(a, z) + lay + sfold(u, z) * fold + off; return np.stack([np.sin(a) * r, yc(z) - np.cos(a) * r, z], -1)
def border(u, z): return _border(u, z) * ss(.905, .885, np.asarray(z, float))
def _border(u, z):
    """rolled hem along edge and lower rim of the cloth"""
    e = np.minimum(np.asarray(u) * .13, np.asarray(z) - hem(u)); e = np.minimum(e, (UE - np.asarray(u)) * .13); return .0030 * ss(.0125, .0105, e) * (.75 + .25 * np.sin(PI * np.clip(e / .0125, 0, 1))) - .0012 * np.exp(-((e - .0140) / .0014) ** 2)
# --- waistband
BZ0, BZ1 = .905, .966
LAY = [0., .335, .67]; lay = lambda a, i: LAY[i] + (.045 * np.sin(np.asarray(a) * (1 + i) + 2.1 * i) if i else 0)                                                  # lower edges of the three flat folds of the waistband
def band(a, t, fold=1.):
    """a angle, t 0 bottom .. 1 top: cloth laid flat round the waist in three folds, each lying over the one below it like a shingle, dipping to the right hip"""
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); dip = -.013 * np.exp(-(wrap_(a + 1.5) / .9) ** 2); z = BZ0 + (BZ1 - BZ0) * t + dip + .002 * np.sin(2 * a + 1); prof = np.full(a.shape, .0022)
    for i in range(3): c = lay(a, i); x = (t - c) / .335; prof = prof + .0044 * ss(-.05, .03, x) * np.clip(1 - .92 * x, 0, 1) * (.8 + .2 * np.sin(3 * a + 2 * i))
    g = .0007 * np.sin(t * 44 + 2.5 * np.sin(2 * a + 1)) * ss(0, .1, t) * ss(1, .9, t); r = _wr(a, z) + prof + g * fold; return np.stack([np.sin(a) * r, yc(z) - np.cos(a) * r, z], -1)
_wz = np.linspace(.88, .98, 11); _wR = None
def _wr(a, z):
    global _wR
    if _wR is None: _wR = gaussian_filter(np.array([np.maximum(_body_hull(q), rad(_A, np.full(180, min(q, .95))) if q < .93 else 0) for q in _wz]), (1.5, 3), mode=('nearest', 'wrap'))
    return map_coordinates(np.pad(_wR, ((0, 0), (6, 6)), mode='wrap'), [np.clip((np.asarray(z) - .88) / .01, 0, 10), (np.asarray(a) % TW) / TW * 180 + 6], order=3, mode='nearest')
# --- sash
PATH = np.array([(.103, -.005, 1.325), (.098, -.070, 1.275), (.075, -.125, 1.215), (.046, -.155, 1.150), (.012, -.145, 1.070), (-.036, -.135, .995), (-.090, -.105, .935), (-.140, -.060, .893), (-.160, -.010, .876), (-.148, .040, .888), (-.105, .070, .945), (-.050, .055, 1.030), (-.004, .055, 1.115), (.040, .060, 1.200), (.078, .045, 1.275)])
HALF = np.array([.022, .025, .030, .034, .036, .040, .050, .061, .064, .060, .048, .038, .033, .030, .025]); NU, NV = 180, 15
def _loop(q, n):
    """closed, evenly spaced curve through the points"""
    from scipy.interpolate import CubicSpline
    p = np.vstack([q, q[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1))]; c = CubicSpline(d, p, bc_type='periodic'); return c(np.linspace(0, d[-1], n, endpoint=False))
def _relax():
    """the sling drawn tight: strands along the cloth shorten, stay side by side and are pushed out of what they lie on"""
    import blouse; V, F, o = [], [], 0; bl = blouse.shell()[:2]
    S = skirt(np.linspace(0, TW, 121)[:, None], np.linspace(.70, .95, 26)[None], fold=1.); B = band(np.linspace(0, TW, 121)[:, None], np.linspace(0, 1, 12)[None], .5); g = [(bv, BT)] + [bl] + [(lambda v, f: (v, tri(outward(v, f))))(*grid(x, close_u=False)) for x in (S, B)]
    T = []
    for v, f in g:
        n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); T.append((v, f))
    v, f = T[2]; T[2:] = [(v, f if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * (v[f[:, 0]] - [0, -.02, 0]) * [1, 1, 0]).sum() > 0 else f[:, ::-1]) for v, f in T[2:]]; trees = [Tree(*q) for q in T]
    q = _loop(np.c_[PATH, HALF], NU); c, hw = q[:, :3], q[:, 3]; s = np.linspace(-1, 1, NV)
    def across(c):
        t = un(np.roll(c, -2, 0) - np.roll(c, 2, 0)); n = near(c)[1]; n = un(gaussian_filter1d(n, 4, axis=0, mode='wrap')); return un(np.cross(n, t))
    def near(p, lim=.09):
        b = np.full(len(p), 9.); N = np.zeros((len(p), 3)); so = b.copy()
        for tr in trees: d, i, q_, _, m = tr.near(p, lim); k = i >= 0; sd = np.where(k, ((p - q_) * m).sum(1), 9.); sd = np.where(np.abs(sd) < .6 * d, 9., sd); u = sd < so; so = np.where(u, sd, so); N = np.where(u[:, None], m, N)
        return so, N
    X = c[:, None] + across(c)[:, None] * (s[None, :, None] * hw[:, None, None]); gap = .0026; _u = np.arange(NU) / NU; LOOSE = np.repeat(.0040 + .020 * np.exp(-((_u - .55) / .055) ** 4), NV)      # room for the knife at the hip only
    for it in range(420):
        X = X + (np.roll(X, 1, 0) + np.roll(X, -1, 0) - 2 * X) * .45                       # tight along
        mid = X[:, NV // 2]; C = X.mean(1); w = across(C); tgt = C[:, None] + w[:, None] * (s[None, :, None] * hw[:, None, None]); X = X + (tgt - X) * .10
        C0 = c; X = X + ((C0 - C) - un(np.roll(C, -1, 0) - np.roll(C, 1, 0)) * ((C0 - C) * un(np.roll(C, -1, 0) - np.roll(C, 1, 0))).sum(1)[:, None])[:, None] * .02      # stays on its way
        so, N = near(X.reshape(-1, 3)); add = np.where(so < gap, np.clip(gap - so, 0, .02), -np.clip(so - LOOSE, 0, .02) * .7); X = X + (N * np.where(so > 8, 0, add)[:, None]).reshape(X.shape)      # laid on the body: drawn in wherever it would hang free
        if it % 60 == 59: L = np.linalg.norm(np.roll(X, -1, 0) - X, axis=2).sum(0); 
    so, N = near(X.reshape(-1, 3)); print('sash length', L.min().round(3), L.max().round(3), 'gap mm', (so.min() * 1e3).round(2), 'highest', (so.max() * 1e3).round(1)); return X
_f = P / 'work/sash_path.npz'; import hashlib; _key = hashlib.md5((PATH.tobytes() + HALF.tobytes() + RB.tobytes() + bytes(str((BZ0, BZ1, PLEAT, GATH, 'laid2',  sfold(np.linspace(0, TW, 9), .8).round(5).tolist())), 'ascii'))).hexdigest()
if not _f.exists() or str(np.load(_f)['key']) != _key: np.savez(_f, X=_relax(), key=_key)
SX = np.load(_f)['X']; SX = gaussian_filter1d(SX, 1.2, axis=0, mode='wrap'); _t = un(np.roll(SX, -1, 0) - np.roll(SX, 1, 0)); _w = np.gradient(SX, axis=1); SN = un(np.cross(_t, _w)); SN = SN * np.sign((SN * (SX - [0, -.03, 1.05]) * [1, 1, 0]).sum()); SN = un(gaussian_filter(SN, (2, 1, 0), mode=('wrap', 'nearest', 'nearest')))
SL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([SX[:, NV // 2], SX[:1, NV // 2]]), axis=0), axis=1))]; SLEN = SL[-1]      # metres along the sling from the shoulder down the front
def _at(A, u, v): return np.stack([map_coordinates(np.pad(A[..., k], ((8, 8), (0, 0)), mode='wrap'), [(np.asarray(u) % 1) * NU + 8, (np.asarray(v) + 1) / 2 * (NV - 1)], order=1, mode='nearest') for k in range(3)], -1)
SP_ = ((-.72, .26, 6.6), (-.10, .32, 7.6), (.52, .27, 6.6))          # crest, way to the trough on its steep side, height mm of the three long folds
def pleat(u, v):
    """three deep folds along the cloth, steep on the lower side, with finer creases on them; deepest at shoulder and hip where it is gathered"""
    u, v = np.broadcast_arrays(np.asarray(u, float) % 1, np.asarray(v, float)); hip = np.exp(-(((u - .52 + .5) % 1 - .5) / .11) ** 2); sh = np.exp(-(((u + .5) % 1 - .5) / .075) ** 2); g = .72 + .50 * hip - .22 * sh; h = np.zeros(u.shape); pv = -1.
    for i, (c, st, H) in enumerate(SP_): d = v - c - .035 * np.sin(TW * (i + 1) * u + 2.2 * i); s = np.where(d < 0, np.clip(1 + d / (c - pv), 0, 1) ** 1.2, np.clip(1 - d / st, 0, 1)); s = s * s * (3 - 2 * s) * .5 + s * .5; h = h + H * 1e-3 * s * (.82 + .18 * np.sin(TW * (i + 2) * u + i)); pv = c + st
    f = .0007 * np.sin(v * 19 + 2.6 * np.sin(TW * 2 * u) + 1.2 * np.sin(TW * 5 * u + 1)); return h * g + f
def sash(u, v, fold=1., off=0.):
    """u 0..1 along the sling (0 on the shoulder, front first), v -1..1 across"""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); lift = .0010; e = ss(1.02, .94, np.abs(v)); h = pleat(u, v) * fold; rim = .0016 * ss(.88, .92, np.abs(v)); return _at(SX, u, v) + _at(SN, u, v) * (lift + np.maximum(h, 0) * e + rim + off)[..., None]
def sheet_(P_, flip=None, ref=None):
    """grid of points -> triangles facing outward"""
    v, f = grid(P_, close_u=False); f = tri(np.array(f)); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); c = v[f[:, 0]] - (np.array([0, -.03, 0]) if ref is None else ref); return v, f if (n * c * [1, 1, 0]).sum() > 0 else f[:, ::-1]
if __name__ == '__main__':
    m = Mesh(); u = np.r_[np.linspace(0, .06, 14)[:-1], np.linspace(.06, UE, 700)]; t = np.r_[np.linspace(0, .03, 14)[:-1], np.linspace(.03, 1, 330)]; Z = hem(u)[:, None] + (ZT - hem(u))[:, None] * t[None]; U = np.repeat(u[:, None], len(t), 1); m.add('Skirt', *sheet_(skirt(U, Z, border(U, Z))), VIOLET)
    a = np.linspace(0, TW, 600); b = np.linspace(0, 1, 70); m.add('Waistband', *sheet_(band(a[:, None], b[None])), (.80, .42, .20)); u = np.linspace(0, 1, 1001); v = np.linspace(-1, 1, 110); m.add('Sash', *sheet_(sash(u[:, None], v[None])), (.80, .45, .15)); m.save(P / 'work/sari.npz'); print({k: len(q[1]) for k, q in m.p.items()}, 'sling', SLEN.round(3))
