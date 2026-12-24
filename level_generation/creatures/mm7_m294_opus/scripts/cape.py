"""Step 1e: the shoulder piece and the long torn cape, draped over the tunic: a height field with a steepest slope for the shoulders, below it hanging folds that part into torn strips of very different width and length. Writes work/cape.npz; low.py and the rig use the same functions."""
from suit import *
from scipy.ndimage import grey_dilation
CLOTH, CLOTH2 = (.165, .16, .165), (.13, .125, .13)
_v, _f = tunic(8); _k = _v[_f].mean(1); _f0 = _f[_k[:, 2] > 1.02]; TT = Tree(_v, _f0)
GX, GY = np.arange(-.36, .3601, .004), np.arange(-.22, .3401, .004)
def _field(slope):
    X, Y = np.meshgrid(GX, GY, indexing='ij'); o = np.stack([X, Y, 0 * X + 1.7], -1).reshape(-1, 3); t = TT.ray(o, [0, 0, -1])[0].reshape(X.shape); H = np.where(np.isfinite(t), 1.7 - t, .9); r = np.hypot(X, Y + .035); H = np.where(r < .066, np.minimum(H, 1.436), H); H = np.minimum(H, 1.442)
    n = 34; a, b = np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1), indexing='ij'); st = -np.hypot(a, b) * .004 * slope; H = grey_dilation(H, structure=st); return gaussian_filter(H, 2.6)
HF = _field(7.5)
def ground(x, y): return map_coordinates(HF, [(np.asarray(x) - GX[0]) / .004, (np.asarray(y) - GY[0]) / .004], order=1, mode='nearest')
# the soft drape over the shoulders: columns of folds round the neck, each with its own torn end. ANG: angle from the clasp (0) to the middle of the back (180), RCH: how far it reaches down there; crests and valleys take turns
ANG = np.radians([0, 13, 25, 36, 46, 55, 64, 73, 82, 92, 102, 113, 124, 136, 149, 163, 180])
RCH = {1: np.array([.040, .043, .048, .062, .090, .118, .152, .178, .200, .224, .250, .278, .300, .325, .330, .335, .330]), -1: np.array([.040, .043, .048, .060, .084, .112, .146, .172, .196, .220, .248, .272, .302, .318, .332, .336, .330])}      # the left and the right side are not torn alike
_tr = np.random.default_rng(5); TEETH = [(float(l) * (.0 if (j % 32) in (0, 1, 2, 29, 30, 31) else 1), float(w)) for j, (l, w) in enumerate(zip(_tr.choice([0, .014, .020, .028, .042, .060], 32, p=[.22, .18, .2, .18, .14, .08]), _tr.uniform(.15, .85, 32)))]      # torn points of the hem on the game mesh: length, place between two columns
def reach(a): b = np.abs(wrapa(a)); return np.where(wrapa(a) >= 0, np.interp(b, ANG, RCH[1]), np.interp(b, ANG, RCH[-1]))
def crest(a): b = np.abs(wrapa(a)); return np.interp(b, ANG, [0, .15, -.3, .45, -.55, .55, -.5, .3, -.45, .3, -.45, .5, -.8, 1, -.9, .8, 0])      # shallow over the shoulder, so that its outline stays round
def wrapa(a): return (np.asarray(a) + PI) % (2 * PI) - PI
RW, CW = 5, 32                                                        # rows and columns of the shoulder piece on the game mesh
_cols = {}
def col(a, off, n=140):
    """line of the shoulder piece at angle a, from the neck outwards and down: points at equal lengths, 0 .. .36 m"""
    key = (round(float(a), 5), off)
    if key not in _cols:
        d = np.array([math.sin(a), -math.cos(a)]); q0 = np.linspace(.035, .10, 200); h0 = 1.7 - TT.ray(np.c_[d[0] * q0, -.035 + d[1] * q0, 0 * q0 + 1.7], [0, 0, -1])[0]; r0 = q0[np.flatnonzero(~(h0 > np.interp(math.cos(a), [-1, 0, 1], [1.432, 1.424, 1.424])))[0]]; r = np.linspace(0, .22, 900); x, y = d[0] * (r0 + r), -.035 + d[1] * (r0 + r); z = ground(x, y) + off; p = np.c_[x, y, z]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, .44, n); _cols[key] = np.stack([np.interp(q, s, p[:, k]) for k in range(3)], 1)
    return _cols[key]
def capelet(a, t, off=.0105, relief=True):
    """a angles, t 0 neck .. 1 hem"""
    a, t = np.asarray(a, float), np.asarray(t, float); out = np.zeros((len(t), len(a), 3))
    for j, b in enumerate(a):
        c = col(b, off); s = t * reach(b); out[:, j] = np.stack([np.interp(s, np.linspace(0, .44, len(c)), c[:, k]) for k in range(3)], 1)
    if relief:
        n = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); s = t[:, None] * reach(a)[None]; w = ss(.05, .26, s); f = .0125 * crest(a) * w; out += n[None] * f[..., None]
    q = out.reshape(-1, 3); g, i_, c, _, m = TT.near(q, .05); h = ((q - c) * m).sum(1); lo = (h < off * .8) & (i_ >= 0); out = np.where(lo[:, None], c + m * off * .8, q).reshape(out.shape)
    return out
def neck(a, T, sink=.008):
    """the upper edge: one even ring round the foot of the collar, inside the cloth of the tunic"""
    a = np.asarray(a, float); z = np.interp(np.abs(wrapa(a)), [0, 1.2, 2.2, PI], [1.418, 1.430, 1.436, 1.436]); c = np.stack([0 * a, 0 * a - .035, z], -1); d = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); h = np.full(len(a), 9.); dz = 0 * d
    for o in np.radians(np.linspace(-6.5, 6.5, 9)):                 # the nearest cloth over the width of a column, also a little lower: no gap opens beside the collar
        for y in (0, -.006): q = np.stack([np.sin(a + o), -np.cos(a + o), 0 * a], -1); x = T.ray(c + [0, 0, y], q, .2)[0]; h = np.minimum(h, np.where(np.isfinite(x), x, .062)) if sink > 0 else np.where(h > 1, 0, h) + np.where(np.isfinite(x), x, .062) / 18
    h = gaussian_filter(h, .5, mode='wrap'); return c + d * (h - sink)[:, None]
# ---- the long cape: strips i, across w -1..1, down z
N = 11
WID = np.array([.95, 1.45, .75, 1.40, .95, 1.60, .80, 1.45, .70, 1.05, 1.65]); BR = -1 + 2 * np.r_[0, np.cumsum(WID)] / WID.sum()
ENDZ = np.array([.215, .060, .410, .045, .270, .085, .330, .060, .240, .150, .035])      # where the strips end: the outer ones and some between trail nearly on the floor, others are torn off at the knee
GAP = np.array([.63, .53, .74, .43, .63, .53, .63, .33, .86, .74])                      # where neighbours part
FORK = {1: (.27, .24), 3: (.22, -.30), 5: (.19, .30), 7: (.24, -.26), 9: (.30, -.24)}   # strips torn into two points: height of the second point, and the side it is on
HOLE = {1: ((.86, .012),), 3: ((.97, .006), (.86, .013), (.74, .009)), 7: ((.53, .019),)}       # border: heights and half widths of a tear that closes again above and below: one long slit, one low and to the side
ROWS = np.array([1.36, 1.25, 1.10, .97, .86, .74, .63, .53, .43, .33, .23, .13])        # rows of the game mesh; tears and gaps sit on them
_rg = np.random.default_rng(8); RAG = _rg.uniform(-1, 1, (N, 2, len(ROWS))); RAG[:, :, 1::2] = np.abs(RAG[:, :, 1::2]); RAG[:, :, ::2] = -np.abs(RAG[:, :, ::2])      # torn edges: in and out by turns, never alike
def tear(b, z):
    """how far the two strips at border b draw back from it round its tear, metres"""
    if b not in HOLE: return 0 * z
    c = [x[0] for x in HOLE[b]]; i, j = (int(np.argmin(np.abs(ROWS - x))) for x in (c[0], c[-1])); return np.interp(-np.asarray(z, float), -np.r_[ROWS[i - 1], c, ROWS[j + 1]], np.r_[0, [x[1] for x in HOLE[b]], 0])
TOPZ_, KZ = 1.270, [0, .15, .4, .65, .9, 1.1, 1.30]
def share(b, right):
    """the wider strip gives more of its cloth to the tear"""
    return WID[b + right] / (WID[b] + WID[b + 1]) if 0 <= b < N - 1 else 0.
def half(z): return np.interp(z, KZ, [.500, .455, .385, .330, .278, .235, .205])
def ymid(z): return np.interp(z, KZ, [.335, .300, .246, .198, .156, .130, .100])        # middle of the back
def yedge(z): return np.interp(z, KZ, [.190, .170, .134, .100, .070, .046, .030])
def capy(x, z):
    """the back of the shoulder piece's drape at x, z: the cape hangs just inside it"""
    yy = np.linspace(-.02, .32, 171); h = ground(np.asarray(x)[..., None] * np.ones(171), np.broadcast_to(yy, (*np.shape(x), 171))); ok = h >= np.asarray(z)[..., None]; return np.where(ok.any(-1), yy[170 - ok[..., ::-1].argmax(-1)], -.02)
def sheet_pt(s, z):
    """the plain hanging sheet at s -1..1, height z"""
    s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); th = s * 1.02; x = half(z) * np.sin(th) / math.sin(1.02); e = (1 - np.cos(th)) / (1 - math.cos(1.02)); y = ymid(z) * (1 - e) + yedge(z) * e; return np.stack([x, y, z], -1)
def strip(i, w, z, off=0., fine=False):
    """strip i of the cape; w -1..1 across, z height; each strip is one hanging fold: round in the middle, valleys at its borders"""
    w, z = np.broadcast_arrays(np.asarray(w, float), np.asarray(z, float)); a, b = BR[i], BR[i + 1]; c, h = (a + b) / 2, (b - a) / 2; gz = np.where(w < 0, GAP[i - 1] if i else 1.0, GAP[i] if i < N - 1 else 1.0); e = ENDZ[i]; t = np.clip((gz - z) / (gz - e), 0, 1); free = (i == 0) * (w < 0) + (i == N - 1) * (w > 0)
    k = (1 - t ** 2.6) ** .85; j_ = np.where(w < 0, 0, 1); rg_ = np.where(j_ == 0, np.interp(-z, -ROWS, RAG[i, 0]), np.interp(-z, -ROWS, RAG[i, 1])); k = k * (1 + .26 * rg_ * ss(0, .25, t)) - 2 * np.where(w < 0, tear(i - 1, z) * share(i - 1, 1), tear(i, z) * share(i, 0)) / (h * half(z)); k = np.where(z <= e + 1e-6, 0, k); k = np.where((free > 0) & (z > .55), 1, k); k = np.where(free > 0, np.minimum(1, k), k)
    side = lambda g: np.clip((g - z) / (g - e), 0, 1); tt = side(GAP[i - 1] if i else GAP[0]) * (1 - w) / 2 + side(GAP[i] if i < N - 1 else GAP[-1]) * (1 + w) / 2      # above its gap a border is shared with the neighbour
    s = c + h * w * k + ((.030 if c < 0 else .070) * np.sign(c) * abs(c) ** 1.5 + .030 * math.sin(i * 2.4)) * tt ** 1.6; p = sheet_pt(s, z); dz = 1e-3; q = sheet_pt(s + 1e-3, z) - p; n = un(np.cross(q, [0, 0, 1.])); n = n * np.sign((n * [0, 1, 0]).sum(-1) + 1e-9)[..., None]
    amp = np.interp(z, [0, .3, .7, 1.1, 1.3], [.022, .032, .027, .012, .002]) * np.clip(2 * h * half(z) / .11, .25, 1.); f = amp * (np.cos(w * PI / 2) * 1.55 * (1 + .25 * math.sin(i * 1.7)) - .75) * (.35 + .65 * k); f = f + (.010 * math.cos(i * 2.9) * tt) ; o = off + f
    if fine: o = o + .0010 * np.sin(w * 5 + z * 9 + i) * np.cos(z * 17 + w * 2 + i * 2)
    p = p + n * o[..., None]; g = np.where(z > 1.02, capy(p[..., 0], z) - .009 + off, 9); p[..., 1] = np.where(z > 1.02, p[..., 1] * ss(1.16, 1.04, z) + np.minimum(p[..., 1], g) * (1 - ss(1.16, 1.04, z)), p[..., 1]); return p
def fork(i, second=False):
    """w and height of the points of a forked strip"""
    e2, w2 = FORK[i]; return (w2 / .30 * .55, e2) if second else (-w2 / .30 * .38, ENDZ[i])
def gapz(i, sg): return (GAP[i - 1] if i else None) if sg < 0 else (GAP[i] if i < N - 1 else None)
if __name__ == '__main__':
    m = Mesh(); a = np.linspace(0, 2 * PI, 420); t = np.linspace(0, 1, 90); O = capelet(a, t); I = capelet(a, t, .0060); rows = np.concatenate([O, I[::-1]]); v, f = grid(rows, close_u=False); m.add('Capelet', v, outward(v, f), CLOTH)
    V, F, o = [], [], 0
    for i in range(N):
        w = np.linspace(-1, 1, 25); z = np.r_[np.linspace(TOPZ_, .75, 60), np.linspace(.75, ENDZ[i], 90)[1:]]; O = strip(i, w[None], z[:, None], .0022, True); I = strip(i, w[None], z[:, None], -.0022, True); rows = np.concatenate([O, I[:, ::-1]], 1); v, f = grid(rows, cap0=True); f = outward(v, f); V.append(v); F += [[x + o for x in q] for q in f]; o += len(v)
    m.add('Cape', np.vstack(V), F, CLOTH); m.save(P / 'work/cape.npz'); print({n: len(q[1]) for n, q in m.p.items()})
