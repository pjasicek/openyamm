"""Helmet, comb and hair. The helmet is a round steel dome with a brim drawn forward and down over the brows, a brass edge and a gold comb of leaves from the crown to the
back; long straight hair falls from under it to the shoulder blades, behind the ears. hi: detailed mesh with the embossing, else the game mesh."""
import numpy as np
from scipy.ndimage import gaussian_filter as gf
from shapes import *
import fast
C0 = lambda K: np.array([0, -.0245, K.EZ + .036])            # middle of the dome's lower edge
RX, RY, RH = .0900, .1080, .0965                            # half width, half depth and height of the dome
def dome_r(a):                                              # outline of the dome's lower edge by angle (0 = front)
    return 1 / np.sqrt((np.sin(a) / RX) ** 2 + (np.cos(a) / RY) ** 2)
def wrap(a): return np.angle(np.exp(1j * a))
def brim(a):
    """Width of the brim and how far its edge drops, by angle: a peak in front, narrow at the sides, a short neck guard behind."""
    f = np.exp(-(wrap(a) / .80) ** 2); b = np.exp(-(wrap(a - np.pi) / .85) ** 2); return .0125 + .0225 * f + .0095 * b, .0070 + .0082 * f + .0065 * b
def scroll(x, y, s=1., turn=1):
    """Height of one embossed volute at the origin, radius about 17 mm."""
    r = np.hypot(x, y) / s; t = np.arctan2(y * turn, x); w = (r / .0068 - t / (2 * np.pi)) % 1; return np.exp(-((w - .5) / .19) ** 2) * ss(.0185, .0150, r) * ss(.0, .0015, r) + np.exp(-(r / .0026) ** 2)
def helmet(K, hi):
    c = C0(K); n = 120 if hi else 20; a = np.arange(n) * 2 * np.pi / n; d = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); R = dome_r(a); w, dr = brim(a); V, kind = [], []; m = 60 if hi else 6; ph = np.linspace(0, 1, m + 1)[:-1] * np.pi / 2 if hi else np.radians([0, 21, 41, 59, 76])
    def emboss(p, t):
        if not hi: return 0.
        x, y, z = p[:, 1], p[:, 2] - c[2], np.abs(p[:, 0]); o = 0.
        for x0, z0, s, tn in ((-.040, .052, 1.65, 1), (.022, .047, 1.25, -1), (-.090, .040, .95, -1), (-.004, .090, .80, 1), (.060, .036, .75, 1)): o = np.maximum(o, scroll(x - x0, y - z0, s, tn))
        o = o * ss(.018, .034, z); return .0026 * o + .0016 * np.exp(-((y - .0105) / .0016) ** 2) + .0014 * np.exp(-((y - .0150) / .0012) ** 2)
    # from the brim's edge inwards and up: outer side
    rows = [(1., 1., .0), (.96, .97, .0024)] + ([(k, k ** 1.25, .0024) for k in np.linspace(.90, .05, 12)] if hi else [(.42, .36, .0022)])
    for q, e, h in rows: V.append(c + d * (R + w * q)[:, None] + np.c_[0 * a, 0 * a, h - dr * e]); kind.append('rim' if q > .93 else 'steel')
    for t in ph:
        p = c + d * (R * np.cos(t) ** .94)[:, None] + np.array([0, 0, .0022 + RH * np.sin(t)]); N = unit((p - c) / np.array([RX ** 2, RY ** 2, RH ** 2])); V.append(p + N * np.reshape(emboss(p, t), (-1, 1)) if hi else p); kind.append('steel')
    V = np.array(V); k = len(V); F = grid(k, n, True); top = c + [0, 0, .0022 + RH]; Vf = np.vstack([V.reshape(-1, 3), top]); F += [((k - 1) * n + i, (k - 1) * n + (i + 1) % n, k * n) for i in range(n)]; q = Vf[list(F[(k - 1) * n - n // 2])]; F = F if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - c) > 0 else [x[::-1] for x in F]
    # underside of the brim and the inside up to above the edge of the hair and brow
    U = [c + d * (R + w)[:, None] + np.c_[0 * a, 0 * a, -dr], c + d * (R + w - .004)[:, None] + np.c_[0 * a, 0 * a, -.0012 - dr], c + d * (R - .0040)[:, None] + np.c_[0 * a, 0 * a, 0 * a - .0008], c + d * (R * .93 - .004)[:, None] + np.c_[0 * a, 0 * a, 0 * a + .034], c + d * (R * .06)[:, None] + np.c_[0 * a, 0 * a, 0 * a + .044]]; U = np.array(U).reshape(-1, 3); Fu = grid(5, n, True); q = U[list(Fu[n + 3])]; Fu = Fu if np.cross(q[1] - q[0], q[2] - q[0])[2] < 0 else [x[::-1] for x in Fu]
    return (Vf, F), (U, Fu)
def comb(K, hi):
    """Crest of seven pointed gold leaves that lean back, highest over the brow, running down to the back of the dome. The teeth are in the outline of the game mesh too."""
    nl = 7; pk = np.arange(nl) / (nl - .45); vl = pk + .60 / (nl - .45); vl[-1] = 1.; kn = np.sort(np.r_[pk, vl]); hk = np.where(np.isin(kn, pk), 1., .72); c = C0(K); s = np.linspace(0, 1, 121) if hi else kn; t = np.radians(np.interp(s, [0, 1], [60, 148])); y = -np.cos(t)
    base = np.c_[0 * t, c[1] + np.sign(y) * RY * np.abs(np.cos(t)) ** .94, c[2] + .0022 + RH * np.sin(t)]; g_ = lambda q: np.c_[0 * q, c[1] - RY * np.cos(q), c[2] + RH * np.sin(q)]; T = unit(g_(t + .01) - g_(t - .01)); N = np.cross(T, [1., 0, 0]); N = N * np.sign(N[:, 2:3] + 1e-9); H = .040 * (1 - .60 * s ** 1.2) * np.interp(s, kn, hk); lean = np.array([0, -1., .15]) * .012 * ss(.22, 0, s)[:, None] + T * (.011 * np.isin(s, pk) * ss(0, .1, s) if not hi else .011 * ss(0, .1, s) * np.interp(s, kn, np.isin(kn, pk).astype(float)))[:, None]; m = 9 if hi else 2; V = []; k = len(s); up = np.interp(s, kn, np.isin(kn, pk).astype(float))
    for sg in (1, -1):
        for j, q in enumerate(np.linspace(0, 1, m)):
            p = base + N * (H * q - .004 * (q == 0))[:, None] + lean * q; th = np.interp(q, [0, .12, .25, .85, 1], [.0085, .0060, .0040, .0032, .0012]) if hi else [.0072, .0026][j]; g = 0.
            if hi: g = .0024 * up ** .8 * ss(.10, .25, q) * ss(1.02, .8, q) + .0014 * np.exp(-((up - 1) / .10) ** 2) * ss(.2, .4, q)
            V.append(p + np.outer(np.ones(k) * th + g, [sg, 0, 0]))
    V = np.array(V).reshape(-1, 3); F = []
    for u, sg in ((0, 1), (1, -1)): f = grid(m, k, base=u * m * k); q = V[list(f[k // 2])]; F += f if np.cross(q[1] - q[0], q[2] - q[0])[0] * sg > 0 else [x[::-1] for x in f]
    a, b = (m - 1) * k, m * k + (m - 1) * k; e = [(a + i, a + i + 1, b + i + 1, b + i) for i in range(k - 1)]; q = V[list(e[k // 2])]; F += e if np.cross(q[1] - q[0], q[2] - q[0])[2] > 0 or np.cross(q[1] - q[0], q[2] - q[0]) @ N[k // 2] > 0 else [x[::-1] for x in e]
    for i, o in ((0, -1), (k - 1, 1)):
        e = [(j * k + i, (j + 1) * k + i, (m + j + 1) * k + i, (m + j) * k + i) for j in range(m - 1)]; q = V[list(e[0])]; F += e if np.cross(q[1] - q[0], q[2] - q[0]) @ (T[i] * o) > 0 else [x[::-1] for x in e]
    return V, F
class Hair:
    """Curtain of straight hair: columns by angle round the back of the head, rows downwards; it hangs from the head and lies on neck and back."""
    A0, A1 = np.radians(103), np.radians(257); B0, B1 = np.radians(80), np.radians(280)          # the curtain; how far round the locks may come
    def __init__(s, K, G):
        s.K = K; s.c = C0(K); na, nz = 91, 90; s.a = np.linspace(s.B0, s.B1, na); s.z = np.linspace(s.c[2] + .012, 1.245, nz); d = np.stack([np.sin(s.a), -np.cos(s.a), 0 * s.a], -1); f = G.F[(G.arm[G.F] < .6).all(1)]; r = np.zeros((nz, na))
        for i, z in enumerate(s.z): t = G.cast(np.tile([0, .0, z], (na, 1)), d, f, far=True); r[i] = np.where(np.isfinite(t), t, np.nan)
        ear = np.zeros_like(r); dr = 1 / np.sqrt((np.sin(s.a) / (RX - .004)) ** 2 + (np.cos(s.a) / (RY - .004)) ** 2); q = -s.c[1] * -np.cos(s.a); dr = dr + s.c[1] * -np.cos(s.a); cap = dr - .0125; r = np.where(np.isfinite(r), r, .02); r = np.minimum(r, .30); w = np.zeros_like(r)
        for i, z in enumerate(s.z):                        # hangs almost straight; shoulders and back push it out, at most to a limit so it stays a curtain
            lim = np.interp(z, [1.25, 1.34, 1.40, 1.50], [.150, .135, .110, .098]) + .02 * np.exp(-((s.a - np.pi) / .7) ** 2); w[i] = np.minimum(np.maximum(r[i] + .008, 0), lim)
        hang = np.minimum.accumulate(np.maximum(w[0], cap - .012)[None] * np.ones((nz, 1)), 0) * np.interp(s.z, [1.25, 1.42, 1.56], [.86, .88, 1.])[:, None]; w = np.maximum(w, hang); s.r = gf(w, (4, 3), mode='nearest'); k = ss(s.c[2] - .022, s.c[2] - .004, s.z)[:, None]; s.r = s.r * (1 - k) + np.minimum(s.r, cap[None]) * k; s.d = d
    def at(s, a, z, off):
        from scipy.ndimage import map_coordinates as mc
        r = mc(s.r, [(s.z[0] - z) / (s.z[0] - s.z[1]), (a - s.a[0]) / (s.a[1] - s.a[0])], order=1, mode='nearest') + off; return np.stack([np.sin(a) * r, -np.cos(a) * r, z], -1)
def hair(K, G, hi):
    H = Hair(K, G); n, m = (145, 100) if hi else (13, 7); u = np.linspace(-1, 1, n); v = np.linspace(0, 1, m); U, W = np.meshgrid(u, v); mid = (H.A0 + H.A1) / 2; half = (H.A1 - H.A0) / 2; sg = np.sign(U)
    # narrower downwards; a little to her left (+x), so that the scabbard on the right stays clear of it
    wd = np.interp(W, [0, .25, .50, .72, .88, 1], [1., .97, .86, .74, .60, .46]); sh = np.interp(W, [0, .35, 1], [0, .0, -.12]); A = mid + half * (U * wd) + sh; ends = np.interp(U, np.linspace(-1, 1, 13), TIPS); z0 = H.c[2] + .010; Z = z0 + (ends - z0) * W
    lock = .0024 * np.sin(U * 21 + 1.2 * np.sin(2.4 * W) + .6) * ss(.05, .3, W) if hi else 0; st = .0010 * np.sin(U * 95 + 2.5 * np.sin(3 * W + U * 3)) + .0008 * np.sin(U * 151 + 3 * np.sin(2 * W + 2)) if hi else 0; T = np.interp(W, [0, .3, .75, 1], [.0120, .0160, .0120, .0030]) * (1 - .75 * np.abs(U) ** 5) * (1 - .55 * ss(.72, 1, W) * (1 - np.cos(U * 6 * np.pi + np.pi) ** 2 * (np.cos(U * 6 * np.pi) < 0))); out = H.at(A, Z, T + lock + st); inn = H.at(A, Z, .0010 + 0 * T); inn[-1] = out[-1] * .5 + inn[-1] * .5; out[-1] = inn[-1]
    V = np.vstack([out.reshape(-1, 3), inn.reshape(-1, 3)]); F = grid(m, n); q = V[list(F[m // 2 * (n - 1) + (n - 1) // 2])]; F = F if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else [x[::-1] for x in F]; N = n * m; D = {(a, b) for x in F for a, b in zip(x, x[1:] + x[:1])}; F += [tuple(N + i for i in x[::-1]) for x in F]
    for c_ in (0, n - 1): e = [(r * n + c_, (r + 1) * n + c_) for r in range(m - 1)]; F += [(b, a, N + a, N + b) if (a, b) in D else (a, b, N + b, N + a) for a, b in e]
    return join((V, F), *temples(K, H, hi), *locks(K, H, hi))
TIPS = [1.366, 1.322, 1.345, 1.296, 1.327, 1.280, 1.318, 1.274, 1.322, 1.290, 1.338, 1.316, 1.360]        # lower edge of the curtain, one after the other a notch and a soft point
# side locks: her left (+1) and right (-1), angle at the top and at the tip, height of the tip, half width
LOCKS = [(1, 101, 100, 1.383, .0120), (1, 108, 114, 1.350, .0130), (1, 96, 91, 1.418, .0090), (-1, 103, 106, 1.426, .0110), (-1, 110, 122, 1.402, .0125), (-1, 97, 96, 1.446, .0085)]
def locks(K, H, hi):
    """Loose locks beside the curtain: from behind the ear down beside the neck, flat and pointed, each of another length."""
    o = []; n, k = (60, 16) if hi else (5, 4)
    for sg, a0, a1, zt, w in LOCKS:
        t = np.linspace(0, 1, n); z0 = K.EZ + .034; z = z0 + (zt - z0) * t; a = np.radians(np.interp(t, [0, 1], [a0, a1]) + 3 * np.sin(t * 5 + a0)); a = a if sg > 0 else 2 * np.pi - a; C = H.at(a, z, np.interp(t, [0, .15, .8, 1], [-.004, .003, .004, .002])); C[:, :2] *= np.minimum(1, np.interp(t, [0, .5, 1], [.086, .088, .092]) / np.linalg.norm(C[:, :2], axis=1))[:, None]; d = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); e = np.stack([np.cos(a), np.sin(a), 0 * a], -1); wd = w * np.interp(t, [0, .3, .65, .88, 1], [.75, 1, .85, .5, .04]); th = .0072 * np.interp(t, [0, .3, .8, 1], [.8, 1, .7, .08]); q = np.arange(k) * 2 * np.pi / k; g = 1 + (.10 * np.sin(5 * q[None] + 3 * t[:, None]) + .06 * np.sin(9 * q[None] + 5 * t[:, None]) if hi else 0)
        V = (C[:, None] + (np.sin(q)[None] * wd[:, None] * g)[..., None] * e[:, None] + (np.cos(q)[None] * th[:, None] * g)[..., None] * d[:, None]).reshape(-1, 3); F = grid(n, k, True); x = V[list(F[0])]; F = F if np.cross(x[1] - x[0], x[2] - x[0]) @ (x.mean(0) - C[0]) > 0 else [y[::-1] for y in F]; o.append((V, F))
    return o
EDGE = np.array([[59, .026], [62.5, .013], [66, -.006], [67.5, -.0005], [72.5, -.0235], [75, -.012], [77.5, -.0185], [81, -.003], [85, .0010], [92, .0030], [99, -.0120], [105, -.036], [112, -.056]])          # hairline: angle from the front, height over the eye
def scalp(K, c):
    """Distance of the scalp from the head's upright axis by angle (degrees) and height; the root of the ear is bridged."""
    from scipy.ndimage import map_coordinates as mc
    A, Z = np.linspace(40, 135, 96), np.linspace(K.EZ - .070, c[2] + .030, 60); a, z = np.meshgrid(np.radians(A), Z); d = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); O = np.stack([0 * a, 0 * a + c[1], z], -1); r = K.cast(O, d, K.head, far=True); r = np.where(np.isfinite(r) & (r < .125), r, np.nan)
    for i in range(len(Z)): g = np.isfinite(r[i]); r[i] = np.interp(A, A[g], r[i][g])
    r = gf(r, 1.5, mode='nearest'); return lambda x, y: mc(r, [(y - Z[0]) / (Z[1] - Z[0]), (x - A[0]) / (A[1] - A[0])], order=1, mode='nearest')
def temples(K, H, hi):
    """Hair combed back from the temples over the ear, under the brim: a thin skin that comes out of the scalp at the hairline."""
    c = H.c; m, n = (30, 260) if hi else (3, len(EDGE)); A = np.linspace(EDGE[0, 0], EDGE[-1, 0], n) if hi else EDGE[:, 0]; zb = K.EZ + np.interp(A, EDGE[:, 0], EDGE[:, 1]); zt = c[2] + .014; W = np.linspace(0, 1, m)[:, None]; Z = zt + (zb - zt) * W; a = np.radians(A)[None] + 0 * Z; r = scalp(K, c)(A[None] + 0 * Z, Z)
    off = (.0048 + .0030 * ss(78, 88, A)) * ss(-.35, .35, (A - EDGE[0, 0]) / 12)[None] * np.interp(W, [0, .55, 1], [1, 1, .04]) - .0007 * (W > .99); off = off + (.0009 * np.sin(A * 1.9 + 9 * W) * np.sin(np.pi * np.clip(W, 0, 1)) if hi else 0); off = np.where(A[None] < EDGE[0, 0] + .1, -.0006, off); lim = dome_r(a) - .0062; r = np.where(Z > c[2] - .004, np.minimum(r + off, lim), r + off); V = np.stack([np.sin(a) * r, c[1] - np.cos(a) * r, Z], -1).reshape(-1, 3); F = grid(m, n); x = V[list(F[n // 2])]; F = F if np.cross(x[1] - x[0], x[2] - x[0])[0] > 0 else [y[::-1] for y in F]; return [(V, F), mirror((V, F))]
def ball(K, B=None):
    """Middle and radius of her left eyeball: it touches the inner edge of the lids, and lies under them everywhere."""
    from scipy.optimize import least_squares
    p = (K.B if B is None else B)[body.json.loads((P / 'scripts/face_ids.json').read_text())['R1']]; r = .0150; y = least_squares(lambda q: np.linalg.norm(p - [K.eye[0], q[0], K.eye[2]], axis=1) - r, [K.eye[1]]).x[0]; c = np.array([K.eye[0], y, K.eye[2]]); return c, np.percentile(np.linalg.norm(p - c, axis=1), 12) - .0002
def eyeballs(K):
    c, r = ball(K); return join(*[dome(c * [s, 1, 1], [0, -1., 0], [0, 0, 1.], r, r, r, 64, 36) for s in (1, -1)])
IRIS, GAZE = .0061, -.0012                                 # radius of the iris; how far its middle lies under the middle of the ball
from gear import dome
COL = {'helmet': (.36, .36, .39), 'under': (.10, .09, .08), 'comb': (.55, .36, .09), 'hair': (.30, .19, .055), 'eyes': (.62, .62, .58)}
def all_(K, G, hi):
    h, u = helmet(K, hi); o = {'helmet': h, 'under': u, 'comb': comb(K, hi), 'hair': hair(K, G, hi)}
    if hi: o['eyes'] = eyeballs(K)
    return o
