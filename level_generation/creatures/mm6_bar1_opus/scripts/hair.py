"""Step 1d: thick dark-red hair, slightly wavy: a side parting on her right, a heavy fringe swept to her left, wider at the shoulders than at the temples, uneven ends on the plates and the shoulder blades.
A plain shell (side curtain and front) under big overlapping locks with an S-curve; fine and game mesh come from the same functions. Writes work/hair.npz and work/hair_paint.npz (colour by lock, for the preview)."""
import suit as SU
from suit import *
HAIR = (.36, .045, .025)
Y0 = -.045; ZS = np.array([1.697, 1.692, 1.679, 1.658, 1.632, 1.600, 1.565, 1.530, 1.490, 1.450, 1.415, 1.385, 1.355, 1.330])
XH = np.array([.0, .034, .059, .079, .093, .102, .107, .112, .119, .126, .127, .121, .110, .102]); YB = np.array([-.045, -.006, .020, .040, .053, .062, .068, .073, .079, .086, .092, .096, .096, .095]); YF = np.array([-.045, -.088, -.118, -.143, -.160, -.166, -.160, -.15, -.15, -.15, -.15, -.15, -.15, -.15])
_s = np.r_[0, np.cumsum(np.hypot(np.diff(ZS), np.diff(XH)))]; SL = _s[-1]; _f = lambda y: PC(_s, y); fz, fx, fb, ff = _f(ZS), _f(XH), _f(YB), _f(YF); s_of_z = lambda z: np.interp(-np.asarray(z, float), -ZS, _s)      # s: way down from the crown
_ed = np.array([[.078, -.112, 1.592], [.072, -.094, 1.565], [.069, -.078, 1.540], [.063, -.068, 1.510], [.056, -.070, 1.470], [.049, -.080, 1.430], [.050, -.090, 1.395], [.054, -.098, 1.360], [.056, -.100, 1.32]])      # front edge of the curtain beside the cheek and the neck
fex, fey = PC(-_ed[:, 2], _ed[:, 0]), PC(-_ed[:, 2], _ed[:, 1]); AE = math.radians(52)
def ell(a, s): x, y = fx(s) * np.sin(a), np.cos(a); return np.stack([x, Y0 - np.where(y > 0, (Y0 - ff(s)) * np.abs(y) ** .92, -(fb(s) - Y0) * np.abs(y) ** .92), fz(s)], -1)
def cur(b, s):
    """b 0 front edge .. .34 at the side .. 1 middle of the back"""
    z = fz(s); X, B = fx(s), fb(s); zz = -np.clip(z, 1.32, 1.592); ex, ey = fex(zz), fey(zz); th = np.clip(b / .34, 0, 1) * PI / 2; ph = np.clip((b - .34) / .66, 0, 1) * PI / 2; ys = Y0 + .006; fr = np.stack([ex + (X - ex) * np.sin(th), ys - (ys - ey) * np.cos(th) - .010 * np.sin(2 * th), z], -1); bk = np.stack([X * np.cos(ph) ** .9, ys + (B - ys) * np.sin(ph) ** .9, z], -1); return np.where((b < .34)[..., None], fr, bk)
a_of_b = lambda b: np.where(b < .34, AE + (PI / 2 - AE) * b / .34, PI / 2 + (b - .34) / .66 * PI / 2)
def side(b, s, sg):
    """hair behind the front edge, sg +1 her left; b may run past 1 to the other side"""
    b, s = np.broadcast_arrays(np.asarray(b, float), np.asarray(s, float)); fl = b > 1; bb = np.where(fl, 2 - b, b); w = ss(s_of_z(1.625), s_of_z(1.560), s)[..., None]; q = ell(a_of_b(bb), s) * (1 - w) + cur(bb, s) * w; return q * np.stack([np.where(fl, -sg, sg), 1 + 0 * b, 1 + 0 * b], -1)
HL = PC(np.radians([-60, -52, -40, -25, -12, 0, 9, 18, 30, 42, 52, 60]), [1.560, 1.578, 1.604, 1.624, 1.636, 1.641, 1.642, 1.634, 1.616, 1.598, 1.580, 1.560])      # hairline over the forehead by angle; her right is negative
END = PC([0, .08, .17, .26, .34, .46, .58, .70, .82, 1., 1.0001], [1.408, 1.412, 1.424, 1.440, 1.446, 1.442, 1.428, 1.408, 1.396, 1.390, 1.390])      # the shell; the locks hang lower
BO = Tree(*join([(bv, BT)] + [(SU.pad(k, *np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 30), indexing='ij'), np.zeros((30, 30)), False).reshape(-1, 3), tri(np.asarray(grid(np.zeros((30, 30, 3)), close_u=False)[1]))) for k in 'LR'])); HT = NT
_r2 = np.random.RandomState(4); NL = 21; LJ = np.r_[_r2.uniform(-1, 1, 64)]
def lockpos(c): return c * NL
def ridge(c, w=.0062):
    """thick locks side by side: round crests, narrow furrows; c runs once round the head"""
    t = c * NL; k = np.floor(t); f = t - k; return w * (np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)) - .72) * (1 + .35 * LJ[(k.astype(int)) % 64])
def strand(c, s, fine): return 0 if not fine else .00095 * np.sin(c * TW * 74 + 3 * np.sin(s * 31 + c * 40)) + .0007 * np.sin(c * TW * 131 + 4 * np.sin(s * 23 + c * 77)) + .0010 * np.sin(c * TW * 43 + 2.5 * np.sin(s * 17 + c * 21))
def clear(p, gap):
    """off the skull, the neck, the shoulders and the plates"""
    sh = p.shape; q = p.reshape(-1, 3).copy()
    for T, g in ((HT, gap), (BO, gap)):
        for _ in range(2): d, i, c, w, n = T.near(q, .2); h = ((q - c) * n).sum(1); so = np.where(h < 0, -d, d); m = (so < g) & (q[:, 2] > 1.30); q[m] = c[m] + un(n[m]) * g
    return q.reshape(sh)
def wave(b, s, sg): return .010 * np.sin(s * 19 + b * 4 + sg) * ss(.14, .30, s)
def side_pt(b, t, sg, off, fine, tuck=0.):
    """t 0 at the crown .. 1 at the ends"""
    b, t = np.broadcast_arrays(np.asarray(b, float), t); bb = np.where(b > 1, 2 - b, b); c = .5 + sg * np.where(b > 1, -1, 1) * 0 + .5 * (1 + sg * (1.18 - np.minimum(b, 2.) * .82) * .5); k = np.floor(c * NL).astype(int); e = END(np.minimum(bb, 1)) - .0085 * LJ[(k * 3 + 5) % 64] - .004 * np.sqrt(np.clip(1 - (2 * (c * NL - k) - 1) ** 2, 0, 1)); s = s_of_z(e) * t; q = side(b + wave(b, s, sg) * .6, s, sg); n = un(np.stack([q[..., 0], q[..., 1] - Y0, .0 * s], -1) * 1. + np.stack([0 * s, 0 * s, ss(.10, .0, s) * .2], -1)); g = ss(.02, .10, s); taper = ss(1.0, .90, t); return q + n * ((ridge(c) * g + strand(c, s, fine) * ss(.0, .05, s) + off + .0105 * np.exp(-(s / .026) ** 2)) - .0060 * (1 - taper) + tuck)[..., None]
def front_pt(a, t, off, fine):
    a, t = np.broadcast_arrays(np.asarray(a, float), t); s1 = s_of_z(HL(np.clip(a, -1.04, 1.04))); s = s1 * t; sh = a + .30 * ss(.2, 1., t) * np.exp(-((a - .1) / .55) ** 2) * 0; q = ell(sh, s); c = .5 + a / TW * .8; n = un(np.stack([q[..., 0], q[..., 1] - Y0, .06 * np.ones_like(s)], -1)); part = np.exp(-((a - .12) / .10) ** 2) * ss(.02, .06, s); c2 = c - .10 * t * np.where(a > .12, 1, -.6); return q + n * (ridge(c2, .0050) * ss(.03, .09, s) + strand(c2, s, fine) * ss(0, .05, s) + off + .0105 * np.exp(-(s / .026) ** 2) + .0078 * np.exp(-((a + .19) / .20) ** 2) * ss(.0, .03, s) * ss(1., .72, t) - .0012 * part - .010 * ss(.86, 1., t))[..., None]
def hp(a, z, h):
    """a point on the shell by its angle (degrees, 0 in front, + her left, may pass 180) and height, h metres outside"""
    a, z, h = np.broadcast_arrays(np.asarray(a, float), z, h); a = (a + 180) % 360 - 180; sg = np.where(a < 0, -1, 1); d = np.abs(a); s = s_of_z(z); b = np.where(d < 90, .34 * (d - 52) / 38, .34 + .66 * (d - 90) / 90); fr = ell(np.radians(d), s); sd = side(np.clip(b, 0, 1), s, 1); w = ss(46, 58, d)[..., None]; q = fr * (1 - w) + sd * w
    n = un(np.stack([q[..., 0], q[..., 1] - Y0, .9 * ss(.10, .0, s) * np.ones_like(h) + .02], -1)); q = q + n * h[..., None]; return q * np.stack([sg, 0 * a + 1, 0 * a + 1], -1)
#   angle and height from the root to the tip; half width; crest; layer (metres outside the shell); wave: size in degrees, phase
FRINGE = [([-9, 8, 26, 44, 60, 74, 82], [1.692, 1.681, 1.657, 1.626, 1.594, 1.556, 1.512], .024, .011, .009, 0, 0), ([-10, 2, 16, 32, 48, 62, 71], [1.687, 1.672, 1.649, 1.622, 1.598, 1.573, 1.545], .020, .010, .012, 0, 0), ([-11, -4, 5, 15, 25, 34], [1.667, 1.656, 1.642, 1.628, 1.616, 1.604], .0135, .008, .013, 0, 0), ([-11, -10, -7, -1, 8], [1.676, 1.660, 1.644, 1.630, 1.619], .0125, .006, .0085, 0, 0),
          ([-8, 22, 48, 68, 84, 95, 100], [1.695, 1.689, 1.668, 1.636, 1.595, 1.548, 1.498], .027, .012, .007, 0, 0),
          ([-14, -26, -40, -54, -67, -78, -84], [1.690, 1.673, 1.640, 1.610, 1.574, 1.534, 1.490], .023, .010, .008, 0, 0), ([-13, -20, -30, -42, -55, -66], [1.671, 1.654, 1.633, 1.610, 1.584, 1.552], .016, .008, .010, 0, 0), ([-14, -40, -62, -80, -92, -100], [1.695, 1.686, 1.656, 1.612, 1.560, 1.505], .026, .011, .006, 0, 0)]
OUTER = [(-60, 1.600, 1.362, .027, 4, .3, 0), (-84, 1.690, 1.434, .034, 6, 1.7, 1), (-109, 1.684, 1.420, .038, 7, .2, 0), (-134, 1.687, 1.388, .040, 7, 2.1, 1), (-159, 1.689, 1.350, .039, 7, .9, 0), (178, 1.689, 1.368, .038, 6, 2.6, 1), (155, 1.689, 1.344, .039, 7, 1.4, 0), (131, 1.687, 1.384, .040, 7, 3.4, 1), (109, 1.684, 1.442, .038, -7, .5, 0), (84, 1.690, 1.436, .034, -6, 1.4, 1), (57, 1.600, 1.404, .027, -4, .5, 0)]
UNDER = [(-52, 1.560, 1.384, .024, 5, 1.2), (-74, 1.590, 1.392, .030, 6, 2.4), (-97, 1.570, 1.404, .032, 6, .6), (-121, 1.500, 1.366, .030, 6, 1.6), (-146, 1.500, 1.364, .030, 6, 2.9), (-170, 1.500, 1.340, .030, 6, .1), (167, 1.500, 1.352, .030, 6, 2.0), (143, 1.500, 1.356, .030, 6, .8), (121, 1.500, 1.432, .030, -6, 1.4), (97, 1.570, 1.410, .032, -6, .8), (74, 1.590, 1.408, .030, -6, 2.2), (53, 1.560, 1.436, .024, -5, 1.0)]
def paths():
    """centre line, outward normal, half width, crest and seed of every lock, at 60 stations"""
    n = 60; t = np.linspace(0, 1, n); o = []; per_ = lambda k, x: np.interp(t, np.linspace(0, 1, len(k)), k) if x == 0 else PC(np.linspace(0, 1, len(k)), np.asarray(k, float))(t)
    def path(a, z, h, w, cr, sd):
        c = hp(a, z, h)
        for _ in range(3): c = gaussian_filter1d(clear(c, .0045), 2.2, axis=0, mode='nearest')
        o.append((c, w, cr, sd))
    for i, (a, z, w, cr, ly, _, _) in enumerate(FRINGE): path(per_(a, 1), per_(z, 1), ly * np.interp(t, [0, .14, .55, .85, 1], [-.5, .55, 1, .75, .25]), w, cr, i)
    for i, (a, z0, z1, w, am, ph, up) in enumerate(OUTER):
        z0 = 1.6962 if z0 > 1.68 else z0; z = fz(s_of_z(z0) + (s_of_z(z1) - s_of_z(z0)) * t); g = ss(.12, .55, t); path(a + am * g * np.sin(TW * (.95 * t) + ph) * 1.0, z, (.0025 + .0030 * up) * np.interp(t, [0, .10, .3, 1], [.0, .4, 1, .9]) + (.0032 if 0 < i < len(OUTER) - 1 else -.0030) * g * (np.sin(TW * 1.15 * t + 1.7 * ph) if 0 < i < len(OUTER) - 1 else 1), w, .0095, 20 + i)
    for i, (a, z0, z1, w, am, ph) in enumerate(UNDER): z = z0 + (z1 - z0) * t; path(a + am * ss(.1, .7, t) * np.sin(TW * .8 * t + ph), z, np.interp(t, [0, .35, 1], [-.0100, -.0025, .0005]) + .003 * t * np.sin(ph * 3 + 3 * t), w, .0085, 40 + i)
    return o
def lock(c, w, cr, sd, fine, rows=None):
    """a thick lock: the crest rises from two thin edges, the inside is flat; its end runs out in a point"""
    n = len(c); t = np.linspace(0, 1, n); T = un(np.gradient(c, axis=0)); N = un(np.stack([c[:, 0], c[:, 1] - Y0, .9 * ss(1.64, 1.69, c[:, 2]) + .02], 1)); N = un(gaussian_filter1d(N - T * (N * T).sum(1)[:, None], 2, axis=0, mode='nearest')); B = np.cross(T, N); W = w * np.interp(t, [0, .10, .34, .62, .80, .93, 1], [.16, .58, .98, 1, .88, .56, .14]); H = cr * np.interp(t, [0, .10, .4, .8, 1], [.55, .8, 1, .8, .12]); sink = -.0065 * np.interp(t, [0, .1, .7, 1], [.3, 1, 1, 0]); lean = .22 * math.sin(sd * 2.4)      # crest off the middle
    if fine:
        x = np.r_[np.linspace(-1, 1, 72), np.linspace(1, -1, 10)[1:-1]]; top = np.r_[np.ones(72), np.zeros(8)]; i = np.arange(n)
        X_ = x[None] * W[:, None]; y = x - lean * (1 - x ** 2); base = np.clip(1 - np.abs(y) ** 2.4, 0, 1)[None] * H[:, None]; q = x[None] + .10 * np.sin(5 * t[:, None] + sd); g = .16 * np.sin(q * 7 + sd) + .10 * np.sin(q * 15 + 2 * sd + 1.2 * np.sin(4 * t[:, None])) + .06 * np.sin(q * 31 + 3 * sd + 1.5 * np.sin(6 * t[:, None] + sd)) + .035 * np.sin(q * 61 + sd); y_ = np.where(top[None] > 0, base * (1 + g) , -.0022 * (1 - x[None] ** 2)) + sink[:, None] * np.abs(x[None]) ** 4; shade = np.where(top[None] > 0, .55 + .50 * base / np.maximum(H[:, None], 1e-6) + .85 * g, .35)
    else:
        i = np.unique(np.round(np.interp(np.linspace(0, 1, rows), [0, 1], [0, n - 1])).astype(int)); x = np.array([-1, -.42 + lean * .8, .42 + lean * .8, 1]); X_ = x[None] * W[i][:, None]; y_ = np.array([0, .93, .93, 0])[None] * H[i][:, None] + np.array([1, 0, 0, 1])[None] * sink[i][:, None]; shade = None
    v = c[i][:, None] + X_[..., None] * B[i][:, None] + y_[..., None] * N[i][:, None]; v, f = grid(v, cap0=True, cap1=True); return v, outward(v, f), shade
def locks(fine):
    o, col = [], []
    for k, (c, w, cr, sd) in enumerate(paths()):
        v, f, sh = lock(c, w, cr, sd, fine, (8 if 20 <= sd < 40 else 7 if sd < 20 and w > .015 else 5)); o.append((v, f))
        if fine: tone = 1 + .10 * math.sin(sd * 5.1); q = np.r_[sh.ravel(), np.full(len(v) - sh.size, .6)] * tone; col.append(q)
    if fine: v = np.vstack([q[0] for q in o]); s_ = np.concatenate(col); m_ = s_ > .45; np.savez(P / 'work/hair_paint.npz', v=v[m_].astype('f4'), s=s_[m_].astype('f4'))
    return join(o)
SHELL = -.0035
def side_cols(fine):
    if fine: return np.linspace(0, 1, 330)
    return np.array([0, .07, .17, .28, .40, .54, .69, .84, 1.])
def build(fine):
    m = Mesh(); parts = []
    for sg in (1, -1):
        b = side_cols(fine); t = np.linspace(0, 1, 231) if fine else np.array([0., .10, .24, .40, .58, .78, 1.]); O = clear(side_pt(b[None], t[:, None], sg, SHELL, fine), .003); ti = t[t > .55][::-1] if fine else np.array([.965, .58]); I = side_pt(b[None], np.minimum(ti, .985)[:, None], sg, -.0130, False); I = clear(I, .0018)
        rows = np.concatenate([O, I]); v, f = grid(rows, close_u=False); t_ = tri(f); nr = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]); c = v[t_].mean(1); k = len(t) * len(b); mt = (t_ < k).all(1); g = (nr[mt] * (c[mt] - [0, Y0, 1.55])).sum(); f = f if g > 0 else [q[::-1] for q in f]
        # the front edge closes to the inside
        e = [r * len(b) for r in range(len(t) + len(ti))]; no = len(t); E = []; j0 = [int(np.argmin(np.abs(t - x))) for x in ti]
        path_o = [i for i in range(no) if t[i] >= .55 - 1e-9]; pin = [no + q for q in range(len(ti))][::-1]; A_ = [e[i] for i in path_o]; B_ = [e[i] for i in pin]; i = j = 0
        while i < len(A_) - 1 or j < len(B_) - 1:
            if j >= len(B_) - 1 or (i < len(A_) - 1 and i / max(len(A_) - 1, 1) <= j / max(len(B_) - 1, 1)): E.append([A_[i], A_[i + 1], B_[j]]); i += 1
            else: E.append([B_[j + 1], B_[j], A_[i]]); j += 1
        n = np.cross(v[E[0][1]] - v[E[0][0]], v[E[0][2]] - v[E[0][0]]); wd = np.array([-sg * .6, -1, 0.]); E = E if n @ wd > 0 else [q[::-1] for q in E]; parts.append((v, [list(q) for q in f] + E))
    a = np.radians(np.linspace(-61, 61, 460)) if fine else np.radians([-60, -44, -28, -13, 0, 13, 28, 44, 60]); t = np.linspace(0, 1.0, 150) if fine else np.array([.05 * 1., .30, .60, .85, 1.]); t = np.where(t == t[0], 0., t); O = clear(front_pt(a[None], t[:, None], SHELL, fine), .003); L_ = front_pt(a, np.ones(len(a)), 0., False); d, _, q, _, n = HT.near(L_, .2); last = q - un(n) * .002 + [0, 0, .010]; rows = np.concatenate([O, last[None]]); v, f = grid(rows, close_u=False); t_ = tri(f); nr = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]); g = (nr * (v[t_].mean(1) - [0, Y0, 1.60])).sum(); parts.append((v, f if g > 0 else [q[::-1] for q in f])); return m, parts
def weld(v, f, e=2e-5):
    """equal points become one, faces without area go: the crown is one point"""
    _, i, inv = np.unique(np.round(v / e).astype('i8'), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); g = []
    for q in f: q = list(dict.fromkeys(int(inv[x]) for x in q)); g += [q] if len(q) > 2 else []
    return v[i], g
def finish(fine):
    m, parts = build(fine); v, f = join(parts); v, f = weld(v, f); m.add('Hair', v, f, HAIR); m.add('Locks', *locks(fine), HAIR); return m
if __name__ == '__main__': m = finish(True); m.save(P / 'work/hair.npz'); print({n: len(q[1]) for n, q in m.p.items()})
