"""The sword in its own space: y to the point, +x the long cutting edge, z the flat; origin in the middle of the grip. Outline traced from the sword master and widened to the sprite's fuller blade.
Out: work/sword_hi.npz, work/sword_lo.npz ('Blade', 'Hilt')."""
from geo import *
from limb import clip, border
from scipy.spatial import Delaunay
PI = math.pi; BONE, WOOD = (.80, .76, .62), (.30, .13, .08); Y0, K = .098, .00080
R_ = [(36, 0), (34, 60), (46, 105), (78, 138), (50, 150), (40, 190), (36, 255), (50, 290), (82, 316), (52, 332), (36, 390), (33, 455), (37, 505), (47, 520), (70, 462), (67, 550), (57, 690), (42, 860), (20, 1020), (-14, 1185)]
L_ = [(-38, 1080), (-55, 990), (-68, 905), (-82, 832), (-60, 862), (-44, 845), (-37, 780), (-38, 710), (-50, 664), (-76, 700), (-106, 772), (-104, 700), (-94, 636), (-86, 574), (-66, 588), (-48, 566), (-36, 500), (-36, 410), (-50, 346), (-82, 380), (-114, 450), (-112, 376), (-100, 314), (-88, 254), (-68, 272), (-48, 250), (-36, 195), (-36, 138), (-56, 100), (-38, 70), (-36, 0)]
O = np.array(R_ + L_, float) * K + [0, Y0]
O[:, 1] = Y0 + (O[:, 1] - Y0) * 1.0
def dens(L, n): return np.vstack([a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None] for a, b in zip(L, np.roll(L, -1, 0))])
def dist(q, L):
    a, b = L, np.roll(L, -1, 0); o = np.full(len(q), 9.)
    for i in range(0, len(q), 5000): x = q[i:i + 5000, None]; ab = b - a; t = np.clip(((x - a) * ab).sum(2) / (ab ** 2).sum(1), 0, 1); o[i:i + 5000] = np.linalg.norm(x - a - t[..., None] * ab, axis=2).min(1)
    return o
SP = np.array([(0, 0), (2, 120), (-2, 300), (4, 470), (2, 640), (2, 800), (-4, 950), (-10, 1080)], float) * K + [0, Y0]            # the ridge
def spine(y): return np.interp(y, SP[:, 1], SP[:, 0])
def thick(q, d):
    """half thickness: ground edges, a ridge along the middle"""
    y = (q[:, 1] - Y0) / (1185 * K); T_ = .0082 * (1 - .55 * np.clip(y, 0, 1)); return T_ * (1 - np.exp(-d / .0095)) * (1 + .55 * np.exp(-np.abs(q[:, 0] - spine(q[:, 1])) / .009))
hi, lo = Mesh(), Mesh(); rng = np.random.default_rng(8)
# game blade: outline points shared by both faces, ridge points inside
ins = [(spine(y), y) for y in np.array([40, 150, 270, 400, 530, 660, 790, 910, 1020, 1100]) * K + Y0]; q = np.vstack([O, ins]); n = len(O); F = Delaunay(q).simplices; F = F[Poly(O).has(q[F].mean(1))]; e1, e2 = q[F[:, 1]] - q[F[:, 0]], q[F[:, 2]] - q[F[:, 0]]; F = np.where((e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] > 0)[:, None], F, F[:, ::-1])
bl = {tuple(sorted(x)) for x in np.sort(np.stack([F, np.roll(F, -1, 1)], 2).reshape(-1, 2), 1).tolist()}; miss = [i for i in range(n) if (min(i, (i + 1) % n), max(i, (i + 1) % n)) not in bl]; print('outline edges missing', miss)
fl = (F < n).all(1); ct = q[F[fl]].mean(1); k_ = len(q) + np.arange(fl.sum()); G = F[fl]; F = np.vstack([F[~fl], np.c_[G[:, 0], G[:, 1], k_], np.c_[G[:, 1], G[:, 2], k_], np.c_[G[:, 2], G[:, 0], k_]]); q = np.vstack([q, ct])
z = np.r_[np.zeros(n), thick(q[n:], dist(q[n:], O))]; z[len(q) - len(ct):] = np.maximum(z[len(q) - len(ct):], .0028); m = len(q); V = np.vstack([np.c_[q, z], np.c_[q, -z]]); lo.add('Blade', V, F.tolist() + (F[:, ::-1] + m).tolist(), BONE)      # each face has its own corners along the sharp edge
# detailed blade: rounded outline, nicks, hammered flat, a shallow groove beside the ridge
c = O.copy(); D_ = dens(c, 14); D_ = D_ + rng.normal(0, .00035, D_.shape); h = .0022; gx = np.arange(O[:, 0].min() - .006, O[:, 0].max() + .006, h); gy = np.arange(Y0 - .002, O[:, 1].max() + .006, h); X, Y = np.meshgrid(gx, gy, indexing='ij'); q = np.c_[X.ravel(), Y.ravel()]; I = np.arange(len(q)).reshape(X.shape); f = np.vstack([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); s = np.where(Poly(D_).has(q), 1, -1) * dist(q, D_); v2, f2 = clip(np.c_[q, 0 * q[:, :1]], f, s); d = dist(v2[:, :2], D_); r = np.random.default_rng(2); rel = sum(np.sin(v2[:, :2] @ (r.normal(size=2) * r.choice([60, 140, 330])) + r.uniform(0, 6)) for _ in range(14)) * .00009; t = thick(v2[:, :2], d) + rel * ss(0, .006, d) - .0011 * np.exp(-((np.abs(v2[:, 0] - spine(v2[:, 1])) - .011) / .003) ** 2) * ss(.004, .012, d); t = np.maximum(t, .0002); m = len(v2); e = border(f2); v = np.vstack([v2 + [0, 0, 1] * t[:, None], v2 - [0, 0, 1] * t[:, None]]); rim = []
for L in e: rim += [[L[i], L[i] + m, L[(i + 1) % len(L)] + m, L[(i + 1) % len(L)]] for i in range(len(L))]
f3 = f2.tolist() + (f2[:, ::-1] + m).tolist() + rim; f3 = outward(v, f3); hi.add('Blade', v, f3, BONE)
# hilt: gnarled dark wood or horn: guard, long knobbly grip and pommel
yy = np.array([.108, .095, .076, .062, .052, -.054, -.065, -.080, -.097, -.114, -.131, -.150, -.171, -.190, -.207, -.219]); rr = np.array([.014, .024, .026, .018, .0126, .0126, .0165, .0225, .0165, .0215, .0265, .0180, .0245, .0280, .0200, .004])
def hilt(N, S, det):
    y = np.linspace(yy[0], yy[-1], N) if det else yy; r = np.interp(-y, -yy, rr) if det else rr; r = gaussian(r, 3) if det else r; a = np.linspace(0, 2 * PI, S, endpoint=False); cx, cz = .0035 * np.sin(y * 34) * ss(-.054, -.11, y), .0030 * np.cos(y * 41) * ss(-.054, -.11, y); g = []
    for i in range(len(y)):
        q = r[i] * (1 + (.13 * np.sin(3 * a + 60 * y[i]) + .09 * np.sin(5 * a - 95 * y[i] + 1) + .05 * np.sin(9 * a + 170 * y[i])) * (1 if not -.054 < y[i] < .052 else .45) * (1 if det else .5)); g.append(np.stack([cx[i] + q * np.cos(a), np.full(S, y[i]), cz[i] + q * np.sin(a) * .92], 1))
    v, f = grid(np.array(g), cap0=True, cap1=True); return v, outward(v, f)
from scipy.ndimage import gaussian_filter1d
def gaussian(a, s): return gaussian_filter1d(a, s, mode='nearest')
def guard(sg, N, S, det):
    p = spline([(0, .080, 0), (sg * .030, .078, .002), (sg * .058, .088, -.003), (sg * .078, .108, .002), (sg * .070, .126, .004)], N); u = np.linspace(0, 1, N); r = np.interp(u, [0, .25, .45, .62, .8, .93, 1], [.020, .0145, .0190, .0130, .0165, .0110, .003]); t = un(np.gradient(p, axis=0)); a = np.linspace(0, 2 * PI, S, endpoint=False); nn = np.array([0, 0, 1.]); b = np.cross(t, nn); g = [[p[i] + (nn * math.cos(x) + b[i] * math.sin(x)) * r[i] * (1 + (.14 * math.sin(3 * x + 14 * u[i]) + .08 * math.sin(6 * x - 21 * u[i])) * (1 if det else .4)) for x in a] for i in range(N)]; v, f = grid(np.array(g), cap0=True, cap1=True); return v, outward(v, f)
for M_, N, S, det, G in ((hi, 200, 48, True, 60), (lo, 0, 8, False, 6)):
    P_ = [hilt(N, S, det), guard(1, G, 24 if det else 6, det), guard(-1, G, 24 if det else 6, det)]; o = 0; V, F = [], []
    for v, f in P_: V.append(v); F += [[i + o for i in p] for p in f]; o += len(v)
    M_.add('Hilt', np.vstack(V), F, WOOD)
hi.save(P / 'work/sword_hi.npz'); lo.save(P / 'work/sword_lo.npz'); print('sword tris', {n: len(tri(q[1])) for n, q in lo.p.items()}, 'length', round(O[:, 1].max() + .218, 3), 'tip y', O[:, 1].max().round(3))
def pic(M_, **k): v, f, c = M_.tris(); v = v[:, [1, 2, 0]] * [1, 1, 1]; return view(v, f, c, k.get('az', 0), k.get('el', 0), at=(.41, 0, 0), size=.62, res=560, wh=2.3)
sheet([pic(hi), pic(hi, az=20, el=60), pic(lo), pic(lo, az=20, el=60)], 1, P / 'work/tmp/sword.png')
