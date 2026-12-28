"""Step 5: her hair: short, tousled, with a parting a little to her right. A thin layer lies on the scalp (hairline uneven, runs out into the skin); on it lie some forty single locks that
overlap: from the parting a long sweep over her left forehead and temple, short ones on the right that leave the forehead open, the sides behind the ears, two layers down the
back. Every lock has its own root, direction, length, width and thickness: lifted at the root, a thin end that lies on the skin. grid() = game mesh, dense() = the same locks finely
sampled with strands for the detailed mesh. Directions are seen from the middle of the skull: azimuth 0 = front, + = her left; elevation 90 = crown."""
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter
from skin import *
import geom
D = np.radians
sph = lambda a, e: np.stack([np.sin(D(a)) * np.cos(D(e)), -np.cos(D(a)) * np.cos(D(e)), np.sin(D(e))], -1)
part = lambda th, x=-.20: unit(np.array([x + .05 * max(0, (th - 70) / 40), -np.cos(D(th)), np.sin(D(th))]))      # points of the parting, th from the hairline (25) over the top (90) to the crown
# hairline of the scalp layer: azimuth, elevation
EDGE = [(-180, -41), (-160, -40), (-140, -34), (-122, -24), (-106, -13), (-92, 8), (-84, 4), (-75, -11), (-68, -9), (-58, 3), (-46, 13), (-32, 19), (-14, 21), (6, 19), (24, 15), (42, 7), (56, -3), (67, -10), (75, -12), (84, 4), (92, 8), (106, -13), (122, -24), (140, -34), (160, -40), (180, -41)]
# locks: root (parting angle, or azimuth and elevation), bow (azimuth, elevation of the point the lock is drawn towards), tip, half width mm, thickness mm, lift mm, twist of the ridge
def locks():
    p = part; s = sph; L = []; R, Q = -.225, -.165          # the two sides of the parting
    def add(r, b, t, w, h, up=0., k=0., fl=0.): L.append((r, s(*b), s(*t), w * .001, h * .001, up * .001, k, fl * .001))      # fl: how far the tip stands off the head, mm
    # lower layer first: sides, back, temples
    for q in (1, -1):
        add(s(q * 100, 66), (q * 88, 44), (q * 76, 2), 15, 4.5, 0, .2 * q); add(s(q * 112, 62), (q * 104, 34), (q * 101, -4), 17, 4, 0, -.2 * q); add(s(q * 126, 60), (q * 120, 26), (q * 113, -24), 17, 4.5, .5, .3 * q, 3.5)
    add(s(165, 60), (142, 24), (127, -33), 18, 5, .5, .3, 5); add(s(-168, 58), (-140, 22), (-131, -31), 17, 4.5, .5, -.2); add(s(172, 52), (158, 14), (150, -43), 17, 4.5, 0, -.3); add(s(-172, 50), (-160, 12), (-149, -40), 18, 5, .5, .4, 5); add(s(180, 46), (177, 8), (171, -45), 16, 4.5, .5, .2, 4); add(s(-176, 44), (-174, 4), (-168, -42), 14, 4, 0, -.3)
    # upper layer of the back: shorter, turned
    add(s(120, 74), (128, 40), (141, -6), 15, 5, 2, -.3, 6); add(s(150, 74), (160, 36), (163, -20), 16, 5, 2, .4, 5); add(s(-150, 72), (-166, 38), (-179, -9), 15, 5, 2.2, -.2, 7); add(s(-124, 72), (-140, 42), (-152, -16), 16, 5, 2, .3, 5); add(s(-104, 70), (-116, 40), (-126, -1), 14, 5, 1.6, -.4, 6); add(s(108, 70), (112, 44), (123, 5), 14, 5, 1.6, .4, 5)
    add(s(150, 82), (178, 58), (-168, 20), 13, 4.5, 2, .3, 7)
    # her right of the parting: short, forehead open
    add(p(84, R), (-80, 58), (-86, 18), 16, 5.5, 1.5, .3); add(p(70, R), (-66, 58), (-74, -17), 17, 6, 1.5, -.3); add(p(58, R), (-62, 48), (-61, 1), 15, 5, 2.5, .4); add(p(50, R), (-42, 45), (-66, -7), 12, 4.5, 2.5, -.4); add(p(47, R), (-40, 42), (-58, 0), 8.5, 3.5, 2, .3)
    add(p(43, R), (-38, 36), (-47, 5), 15, 4, 1.5, .3); add(p(35, R), (-26, 32), (-54, 12), 12, 3.5, 2, -.2); add(p(98, R), (-100, 66), (-102, 32), 14, 5, 1.6, -.2, 5)
    # her left: the long sweep, front tips over the forehead, the outer ones down to the temple; three lengths mixed
    add(p(98, Q), (92, 68), (98, 28), 15, 5, 1.6, .2, 5); add(p(86, Q), (76, 60), (79, 16), 17, 5.5, 2, -.3); add(p(77, Q), (62, 56), (71, -19), 17, 6, 2.5, .3); add(p(70, Q), (52, 54), (60, -8), 16, 5, 1.5, -.3)
    add(p(61, Q), (41, 50), (55, -10), 11.5, 5.5, 3, .4); add(p(58, Q), (38, 48), (48, -3), 9, 4.5, 2.5, -.3); add(p(55, Q), (29, 47), (42, 5), 11, 4.5, 2, -.2); add(p(48, Q), (20, 43), (35, -12), 10, 5.5, 3.5, .4); add(p(45, Q), (15, 42), (28, -5), 8.5, 5, 3, -.3); add(p(43, Q), (10, 39), (20, 5), 9.5, 4.5, 2.5, -.4); add(p(38, Q), (4, 36), (13, -6), 8.5, 5, 3.5, .3); add(p(40, Q), (0, 37), (6, 1), 7.5, 4, 2.5, -.3); add(p(46, Q), (-4, 38), (-1, 9), 9, 3.5, 2, -.2); add(p(41, Q), (-10, 32), (-9, 12), 10, 3, 1.2, .2)
    # top: locks that cross the others, the tousle
    add(p(88), (34, 70), (28, 30), 12, 4.5, 3, .3, 2); add(p(96), (70, 74), (54, 34), 12, 4.5, 3, -.3, 4); add(p(74), (-48, 66), (-50, 38), 12, 4.5, 3.5, .2)
    return L
class Hair:
    def __init__(s, K):
        X, F = K.X, tris(K.F); s.eye = K.eye; EZ = K.eye[2]; s.C = np.array([0, float(np.mean([X[X[:, 2] > EZ][:, 1].min(), X[X[:, 2] > EZ][:, 1].max()])) + .010, EZ + .026]); s.az = np.linspace(-np.pi, np.pi, 181)[:-1]; s.el = np.linspace(-1.35, np.pi / 2, 100); a, e = np.meshgrid(s.az, s.el); d = np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1).reshape(-1, 3); t = fast.cast(np.repeat(s.C[None], len(d), 0), d, X, F, far=False); R = np.where(np.isfinite(t), t, .1).reshape(a.shape)
        ear = (np.abs(np.abs(np.degrees(a)) - 95) < 21) & (np.degrees(e) > -42) & (np.degrees(e) < 48); R2 = R.copy()                 # the scalp under the ears: across from the skin in front of and behind them
        for j in range(R.shape[0]):
            for i0, i1 in ((-1, 0), (0, 1)):
                m = ear[j] & ((s.az < 0) == (i1 == 0)); i = np.nonzero(m)[0]
                if len(i): lo, hi = i[0] - 1, (i[-1] + 1) % 180; R2[j, i] = R[j, lo] + (R[j, hi] - R[j, lo]) * (np.arange(len(i)) + 1) / (len(i) + 1)
        R = np.minimum(R2, .16); s.R = gaussian_filter(R, (.8, .8), mode=('nearest', 'wrap')); s.Rs = gaussian_filter(R, (3, 4), mode=('nearest', 'wrap')); q = np.array(EDGE, float); s.e = PC(q[:, 0], q[:, 1]); s.L = locks(); rng = np.random.default_rng(5); s.rn = rng.uniform(-1, 1, (len(s.L), 6)); s.ph = rng.uniform(0, 6.28, 8)
    def ang(s, d): return np.degrees(np.arctan2(d[..., 0], -d[..., 1])), np.degrees(np.arcsin(np.clip(d[..., 2], -1, 1)))
    def rad(s, d, smooth=False):
        d = unit(d); a = np.arctan2(d[..., 0], -d[..., 1]); e = np.arcsin(np.clip(d[..., 2], -1, 1)); R = s.Rs if smooth else s.R; fa = (a + np.pi) / (2 * np.pi) * 180; i = np.floor(fa).astype(int); u = fa - i; fe = np.clip((e + 1.35) / (np.pi / 2 + 1.35) * 99, 0, 98.999); j = fe.astype(int); w = fe - j; g = lambda q: R[q, i % 180] * (1 - u) + R[q, (i + 1) % 180] * u; return g(j) * (1 - w) + g(j + 1) * w
    def line(s, a):
        """elevation of the hairline: uneven"""
        a = (np.asarray(a, float) + 180) % 360 - 180; return s.e(a) + 1.3 * np.sin(D(a) * 9 + s.ph[0]) + 1.0 * np.sin(D(a) * 17 + s.ph[1])
    def edge(s, a): return sph(np.asarray(a, float), s.line(a))
    def cap(s, d):
        """height of the scalp layer over the skin"""
        a, e = s.ang(d); aa = np.abs(a); v = PC([-60, -40, -20, 0, 25, 45, 62, 90], [.002, .004, .0065, .0085, .0110, .0125, .0125, .0125])(e); v = v * (1 - .55 * np.exp(-((aa - 93) / 17) ** 4) * ss(50, 30, e)); v = v + .003 * ss(120, 160, aa) * ss(70, 40, e) * ss(-25, 5, e)
        v = v + .0016 * ss(82, 40, aa) * ss(12, 34, e) * ss(82, 48, e)                 # a little fuller over the forehead, no corner there from the side
        v = v + .0045 * ss(105, 150, aa) * ss(28, 48, e) * ss(86, 66, e)                 # and round behind the crown, where the skull is flat
        u = unit(d); v = v - .0034 * np.exp(-((u[..., 0] + .195) / .055) ** 2) * ss(-.15, .1, -u[..., 1]) * ss(8, 24, e)                 # the parting is a groove
        v = np.maximum(v, .002); return v * ss(-1, 17, e - s.line(a)) + .0003
    def lock(s, k, t, u, fine=0.):
        """points of lock k: t 0 root .. 1 tip, u -1..1 across (arrays of one shape)"""
        r, b, q, W, H, up, tw, fl = s.L[k]; rn = s.rn[k]; T = t[..., None]; path = lambda x: unit((1 - x) ** 2 * r * .9 + 2 * x * (1 - x) * b * 1.1 + x * x * q); d = path(T); g = unit(path(T + .02) - path(T - .02)); side = np.cross(d, g)
        w = W * 1.12 * (.03 + .97 * ss(.03, .56, t)) * np.maximum(1 - ss(.38, 1.02, t) ** 1.25, 0) ** .9; w = np.maximum(w, .0004); cur = .10 * W / .015 * rn[0] * np.sin(np.pi * np.clip(t, 0, 1) * 1.3) * ss(.3, 1, t); dd = unit(d + side * ((w * u / .10) + cur * .35)[..., None])
        ridge = .30 * tw / .4; x = np.where(u > ridge, (u - ridge) / (1 - ridge), (ridge - u) / (1 + ridge)); prof = 1 - np.clip(x, 0, 1) ** 1.7; env = ss(.10, .58, t) * (1 - .80 * ss(.45, 1., t)); env = env * (1 - .72 * ss(46, 70, np.degrees(np.arcsin(np.clip(dd[..., 2], -1, 1))))); lift = up * ss(.16, .55, t) * (1 - ss(.55, .98, t)); h = s.cap(dd) + (H + lift) * env * prof + np.where(np.ndim(fine) or fine, .0015, .0015 * prof - .0013 * (1 - prof) * ss(1.02, .85, t)) * ss(.02, .30, t) * (1 - .75 * ss(.6, 1., t)) - .0018 * ss(.06, 0, t) + .0009 * ss(.75, 1, t); h = np.where(np.abs(u) > 1.0001, -.0012, h) + fl * ss(.52, 1.02, t) ** 1.4; dd = np.where(np.abs(u)[..., None] > 1.0001, unit(d + side * ((w * np.sign(u) * .98 / .10) + cur * .35)[..., None]), dd)
        if np.ndim(fine) or fine: h = h + fine * env * (.00055 * np.sin(u * 9 + 5 * rn[1] + 2.5 * t) + .0004 * np.sin(u * 19 + 9 * rn[2] - 3 * t) + .0003 * np.sin(u * 33 + 7 * rn[3] + 4 * t)) * (1 - np.abs(u) ** 6)
        c_ = s.cap(dd); q_ = ss(.025, .10, t); h = c_ + (h - c_) * q_ - .0014 * (1 - q_)                 # the root goes under the scalp layer: no open end at the parting
        return s.C + dd * (s.rad(dd, True) * (1 - ss(.4, .8, t)) + s.rad(dd) * ss(.4, .8, t) + np.maximum(h, -.0016))[..., None]
    def scalp(s, A, rows, fine=0.):
        top = sph(np.array([180.]), np.array([84.]))[0]; n = len(A); X = []; E = s.edge(A); w = np.arccos(np.clip(E @ top, -1, 1))
        for t in rows:
            d = (np.sin((1 - t) * w)[:, None] * top + np.sin(t * w)[:, None] * E) / np.sin(w)[:, None]; h = s.cap(d); h = h + fine * .0005 * np.sin(D(A) * 60 + 3 * np.sin(D(A) * 7)) * ss(.1, .4, t) * ss(1., .9, t); h = np.where(t > .985, -.0012, h); X.append(s.C + d * (s.rad(d) + h)[:, None])
        d = top; V = np.vstack(X + [(s.C + d * (s.rad(d) + s.cap(d)))[None]]); F = []; m = len(rows)
        for i in range(m - 1):
            for j in range(n): a, b, c, e = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; F += [[a, e, c], [a, c, b]]
        F += [[m * n, j, (j + 1) % n] for j in range(n)]; return V, np.array(F)
    def out(s, V, F): N = geom.tri_normals(V, F); c = V[F].mean(1) - s.C; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); return F if (n * c).sum() > 0 else F[:, ::-1]
    def strip(s, k, ts, us, fine=0.):
        t, u = np.meshgrid(ts, us, indexing='ij'); X = s.lock(k, t, u, fine); m, n = t.shape; V = np.vstack([X[:-1].reshape(-1, 3), X[-1, n // 2][None]]); F = []
        for i in range(m - 2):
            for j in range(n - 1): a, b, c, e = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j; F += [[a, b, c], [a, c, e]] if j >= n // 2 else [[a, b, e], [b, c, e]]
        i = m - 2; F += [[i * n + j, i * n + j + 1, (m - 1) * n] for j in range(n - 1)]; F = np.array(F); return V, s.out(V, F)
    def make(s, A, rows, ts, us, fine=0.):
        V, F = s.scalp(A, rows, fine); F = s.out(V, F); vs, fs, ns, k = [V], [F], [geom.tri_normals(V, F)], len(V); s.piece = [np.full(len(V), -1)]
        for i in range(len(s.L)): r = .30 * s.L[i][6] / .4; U = np.array([-1, r, 1]) if us is None else us; t0, ts = ts, s.steps(i, ts) if us is None else ts; v, f = s.strip(i, ts, U, fine); vs.append(v); fs.append(f + k); nv = geom.tri_normals(v, f); tv = np.r_[np.repeat(ts[:-1], len(U)), 1.]; q = ss(.10, .66, tv)[:, None]; ns.append(unit(unit(v - s.C) * (1 - q) + nv * q)); k += len(v); s.piece.append(np.full(len(v), i)); ts = t0      # at the root a lock is shaded like the scalp it grows out of
        s.piece = np.concatenate(s.piece); s.N = np.vstack(ns); return np.vstack(vs), np.vstack(fs), 0
    def steps(s, i, ts):
        """every lock has its own rows, so the corners of neighbours do not line up in the outline; the small ones have one row less"""
        r, b, q = s.L[i][:3]; x = np.linspace(.10, 1, 60)[:, None]; d = unit((1 - x) ** 2 * r * .9 + 2 * x * (1 - x) * b * 1.1 + x * x * q); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]; n = 6 if s.L[i][3] < .0098 else 7 if a[-1] < 1.45 else 8
        k = np.arange(1, n - 1) + .38 * s.rn[i, 4]; m = np.interp(np.clip(k / (n - 1), 0, .97) * a[-1], a, x[:, 0]); m[-1] = min(m[-1], .86); return np.r_[.03, m, 1.]      # equal steps on the head, so no long chord cuts a corner
    def grid(s): a = np.r_[-174, -160, -146, -132, -119, -107, -96, -85, -76, -66, -53, -38, -22, -6, 11, 28, 44, 58, 69, 78, 87, 97, 108, 120, 133, 147, 160, 174.]; return s.make(a, np.array([.12, .23, .33, .43, .53, .63, .73, .83, .92, 1.]), np.array([.03, .16, .30, .45, .62, .81, 1.]), None)
def seen(V, F, X, T, n=260):
    """triangles that can be seen from some direction from outside (hair and head move as one piece)"""
    k = np.arange(n) + .5; z = 1 - 2 * k / n; a = np.pi * (1 + 5 ** .5) * k; D_ = np.c_[np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z]; D_ = D_[D_[:, 2] > -.75]; q = V[F]; N = unit(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])); m_ = 7; W = np.array([(i, j, m_ - i - j) for i in range(m_ + 1) for j in range(m_ + 1 - i)], float) + .12; W /= W.sum(1)[:, None]; W = W[np.random.default_rng(0).permutation(len(W))]; T = T[X[T][:, :, 2].min(1) > V[:, 2].min() - .02]; av, af = np.vstack([V, X]), np.vstack([F, T + len(V)]); o = np.zeros(len(F), bool)
    for w in W:
        p = np.einsum('k,nkj->nj', w, q) + N * 2e-4
        for d in D_:
            i = np.flatnonzero(~o & (N @ d > .02))
            if len(i): h = fast.cast(p[i], np.tile(d, (len(i), 1)), av, af, far=False); o[i[~np.isfinite(h)]] = True
    return o
def dense(H): return H.make(np.linspace(-180, 180, 361)[:-1], np.linspace(.02, 1, 60), np.linspace(0, 1, 46), np.r_[-1.001, np.linspace(-1, 1, 25), 1.001], 1.)
if __name__ == '__main__':
    import sys; from headpic import colours, eyes; from PIL import Image; K = Skin(2); H = Hair(K); f = tris(K.F); c0 = K.X[f].mean(1); f = f[(c0[:, 2] > 1.42) & (np.abs(c0[:, 0]) < .14)]; col = colours(K.X, f, K.C, K.eye); rad = np.median(np.linalg.norm(K.C[np.unique(np.concatenate(face.ID['LID'][:2]))] - K.eye, axis=1)) - .0003; ev, ef, ec = eyes(K.eye, rad); SN = normals(K.X, K.F)
    for nm, mk in (('hi', dense), ('lo', Hair.grid)):
        V, F, _ = mk(H)
        if nm == 'lo': K0 = Skin(0); k_ = seen(V, F, K0.X, tris(K0.F)); print('hidden', (~k_).sum(), 'of', len(k_)); F = F[k_]
        vv = np.vstack([K.X, ev, V]); ff = np.vstack([f, ef + len(K.X), F + len(K.X) + len(ev)]); cc = np.vstack([col, ec, np.tile([.62, .62, .63], (len(F), 1))]); nn = np.vstack([SN, geom.tri_normals(ev, ef), H.N]); at = (0, K.eye[1] + .07, K.eye[2] + .012)
        fast.save([[fast.draw(vv, ff, cc, a, e, at, .30, 640, 2, N=nn, persp=1.0) for a, e in q] for q in (((0, 0), (-45, 0), (45, 0), (-90, 0)), ((-140, 0), (180, 0), (0, 50), (90, 0)))], P / f'work/tmp/hair_{nm}.png'); print(nm, len(F), 'crown', V[:, 2].max().round(4))
