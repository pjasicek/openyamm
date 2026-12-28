"""Armour, crown, mail, belt, shoes and staff as parametric surfaces: the same functions give the detailed mesh (dents, engraving, mail rings) and the
game mesh (few points, same outline). parts.py hi|lo -> work/s_parts_<level>.npz. Metres, facing -Y; .L parts are mirrored later."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from sdf import lattice
import skel
P = Path(__file__).resolve().parents[1]; LV = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('hi', 'lo') else 'lo'; HI = LV == 'hi'; out = {}; CY = .012; pi = math.pi
def put(n, *vf):
    V, F, o = [], [], 0
    for v, f in vf: V.append(np.asarray(v, float)); F.append(np.asarray(f, int) + o); o += len(v)
    if not F: return
    q = [np.c_[f, f[:, 2]] if f.shape[1] == 3 else f for f in F]; out[n] = np.concatenate(V), np.concatenate(q)
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def grid(S, cu=False, cv=False, flip=False):
    """(nu, nv, 3) points -> vertices and quads; cu / cv closed in that direction."""
    n, m = S.shape[:2]; i, j = np.meshgrid(np.arange(n if cu else n - 1), np.arange(m if cv else m - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); a = (i + 1) % n; b = (j + 1) % m; f = np.stack([i * m + j, a * m + j, a * m + b, i * m + b], 1); return S.reshape(-1, 3), (f[:, ::-1] if flip else f)
def normals(S, cu=False, cv=False):
    def d(ax, c): return (np.roll(S, -1, ax) - np.roll(S, 1, ax)) if c else np.gradient(S, axis=ax)
    return unit(np.cross(d(0, cu), d(1, cv)))
def noise(S, amp, size, seed): p = S.reshape(-1, 3); i0 = np.floor(p / size).astype(int); lo = i0.min(0); L = np.random.default_rng(seed).uniform(-1, 1, i0.max(0) - lo + 2); t = p / size - i0; t = t * t * (3 - 2 * t); i = i0 - lo; r = 0
def noise(S, amp, size, seed):
    p = S.reshape(-1, 3); i0 = np.floor(p / size).astype(int); lo = i0.min(0); L = np.random.default_rng(seed).uniform(-1, 1, i0.max(0) - lo + 2); t = p / size - i0; t = t * t * (3 - 2 * t); i = i0 - lo; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + L[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2])
    return (r * amp).reshape(S.shape[:-1])
def dents(S, seed, k=1.0):
    """Hammered, old steel: broad waves, a few real dents, scratches."""
    if not HI: return 0
    d = noise(S, .0011 * k, .045, seed) + noise(S, .0005 * k, .016, seed + 1); r = np.random.default_rng(seed + 2); q = S.reshape(-1, 3)
    for i in range(7): c = q[r.integers(len(q))]; w = r.uniform(.006, .014); d = d - r.uniform(.0012, .0026) * k * np.exp(-((S - c) ** 2).sum(-1) / w ** 2)
    return d
def curve(pts, n, closed=False):
    p = np.asarray(pts, float); p = np.vstack([p, p[:1]]) if closed else p; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** .7)]; c = CubicSpline(d, p, bc_type='periodic' if closed else 'natural'); t = np.linspace(0, d[-1], 600); q = c(t); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return c(np.interp(np.linspace(0, s[-1], n + 1 if closed else n), s, t))[:n]
def bar(c, nrm, w, h, closed=False, m=None, ends=True, twist=False):
    """Swept metal edge: half width w across, height h along nrm (both numbers or per point)."""
    c = np.asarray(c, float); n = len(c); t = unit((np.roll(c, -1, 0) - np.roll(c, 1, 0)) if closed else np.gradient(c, axis=0)); u = unit(np.asarray(nrm) - t * (np.asarray(nrm) * t).sum(1)[:, None]); s = np.cross(t, u); w, h = np.broadcast_to(w, n), np.broadcast_to(h, n)
    if HI: a = np.linspace(0, 2 * pi, 18, endpoint=False); sec = np.c_[np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8]
    else: sec = np.array(m if m is not None else [(-1, -.3), (-.7, .6), (0, .95), (.7, .6), (1, -.3)])
    op = not HI and m is None; S = np.stack([c + s * (w * x)[:, None] + u * (h * y)[:, None] for x, y in sec], 1)
    if HI: S = S + (noise(S, .0004, .012, 5))[..., None] * unit(S - c[:, None])
    v, f = grid(S, closed, not op); q = v[f]; nn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); dd = q.mean(1) - c[f[:, 0] // len(sec)]; f = f if (nn * dd).sum() > 0 else f[:, ::-1]; r = [(v, f)]
    if not closed and ends and not op:
        for i, sg in ((0, -1), (n - 1, 1)): e = np.vstack([S[i], c[i]]); k = len(sec); g = np.array([(j, (j + 1) % k, k) for j in range(k)]); nn = np.cross(e[g[0, 1]] - e[g[0, 0]], e[g[0, 2]] - e[g[0, 0]]); r.append((e, g if nn @ t[i] * sg > 0 else g[:, ::-1]))
    vv = np.concatenate([x[0] for x in r]); o = np.cumsum([0] + [len(x[0]) for x in r]); return vv, np.concatenate([np.c_[f, f[:, 2]] + a if f.shape[1] == 3 else f + a for (_, f), a in zip(r, o)])
def out_from(v, f, c):
    """Turns all faces of a part away from the axis or point c (N,3 or 3)."""
    q = v[f]; nn = np.cross(q[:, 2] - q[:, 0], q[:, -1] - q[:, 1]); return v, (f if (nn * (q.mean(1) - c)).sum() > 0 else f[:, ::-1])
def sheet(S, cu, t, lining, edges, away=None):
    """Outer surface S (u around, v along) plus a lining t behind it (coarse factor = lining step) and closed edge strips at the named v ends."""
    N = normals(S, cu); v, f = grid(S, cu); q = v[f]; nn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); sg = 1 if away is None or (nn * (q.mean(1) - away(q.mean(1)))).sum() > 0 else -1; N = N * sg; f = f if sg > 0 else f[:, ::-1]; I = S - N * t; o = (v, f), None, []
    a, b = lining; I2 = I[::a][:, sorted(set(list(range(0, S.shape[1], b)) + [S.shape[1] - 1]))] if cu else I[sorted(set(list(range(0, S.shape[0], a)) + [S.shape[0] - 1]))][:, sorted(set(list(range(0, S.shape[1], b)) + [S.shape[1] - 1]))]; vi, fi = grid(I2, cu, flip=sg > 0); E = []
    for e in edges: j = 0 if e == 0 else -1; r = np.stack([S[:, j], I[:, j]], 1); ve, fe = grid(r, cu); q = ve[fe]; nn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); d = (S[:, j] - S[:, 1 if j == 0 else -2]); d = d[fe[:, 0] // 2]; E.append((ve, fe if (nn * d).sum() > 0 else fe[:, ::-1]))
    return (v, f), (vi, fi), E
# ---------------------------------------------------------------- mail
def mail(U, V, pu=.0098, pv=.0078):
    """Height of a mail weave at cloth coordinates in metres: rings in rows, every second row shifted, each ring leaning on the row below."""
    j0 = np.round(V / pv); h = np.zeros_like(U)
    for dj in (-1, 0, 1):
        j = j0 + dj; sh = np.where(np.mod(j, 2) == 0, 0, .5); i = np.round(U / pu - sh); x = U - (i + sh) * pu; y = V - j * pv; r = np.hypot(x, y); w = np.clip(1 - ((r - pu * .47) / .00125) ** 2, 0, 1) ** .5; h = np.maximum(h, w * (.00125 + .00055 * np.clip(-y / (pu * .5), -1, 1) * np.where(np.mod(j, 2) == 0, 1, 1)))
    return h
def arclen(S, ax):
    d = np.linalg.norm(np.diff(S, axis=ax), axis=-1); z = np.zeros_like(np.take(d, [0], ax)); return np.concatenate([z, np.cumsum(d, ax)], ax)
def ring_mail(S, N, cu=True, amp=1.0):
    if not HI: return S
    U = arclen(S, 0); U = U - U.mean(0, keepdims=True); U = U / max(np.ptp(U[:, S.shape[1] // 2]), 1e-6) * np.ptp(U[:, S.shape[1] // 2]); k = np.ptp(U, axis=0); n = np.maximum(1, np.round(k.mean() / .0098)); U = (U / k) * n * .0098; V = arclen(S, 1).mean(0, keepdims=True) * np.ones((S.shape[0], 1)); return S + N * (mail(U, V) * amp)[..., None]
# ---------------------------------------------------------------- trunk: superellipse rings
def tab(rows): r = np.array(rows, float); return lambda z: [PchipInterpolator(r[:, 0], r[:, i], extrapolate=True)(z) for i in range(1, r.shape[1])]
T1 = tab([(1.020, .136, .116, .106), (1.060, .154, .124, .110), (1.100, .165, .131, .112), (1.126, .166, .134, .113), (1.16, .167, .140, .114), (1.20, .162, .138, .114), (1.24, .153, .130, .112), (1.284, .142, .115, .107), (1.33, .131, .090, .099), (1.375, .112, .080, .092), (1.40, .10, .076, .085)])
T2 = tab([(1.020, .136, .112, .106), (1.05, .150, .116, .109), (1.09, .159, .119, .111), (1.13, .158, .123, .111), (1.20, .150, .120, .106)])
T3 = tab([(.930, .126, .103, .100), (.960, .124, .103, .099), (.985, .121, .103, .098), (1.03, .126, .106, .099), (1.12, .138, .108, .102)])
def body(T, th, z, d=0):
    a, bf, bb = T(z); s, c = np.sin(th), np.cos(th); b = np.where(c > 0, bf, bb); r = (np.abs(s / a) ** 2.3 + np.abs(c / b) ** 2.3) ** (-1 / 2.3) + d; x = r * s; y = CY - r * c
    if T is T1:                                            # a breast crease in front, two ridges behind
        k = np.exp(-(x / .013) ** 2) * np.clip((z - 1.13) / .05, 0, 1) * np.clip((1.36 - z) / .06, 0, 1); y = np.where(c > 0, y + .0065 * k, y - .0085 * np.exp(-((np.abs(x) - .048) / .022) ** 2) * np.clip((z - 1.08) / .06, 0, 1) * np.clip((1.33 - z) / .06, 0, 1) + .004 * np.exp(-(x / .012) ** 2)); y = np.where(c > 0, y - .0045 * np.exp(-((np.abs(x) - .062) / .036) ** 2) * np.clip(1 - np.abs(z - 1.225) / .075, 0, 1), y)
    return np.stack([x, y, z * np.ones_like(x)], -1)
rad = np.radians
def arch1(th): x = np.abs(.150 * np.sin(th)); return 1.126 + .058 * (.5 + .5 * np.cos(pi * np.clip(x / .108, 0, 1)))
def arch2(th): x = np.abs(.150 * np.sin(th)); e = np.clip(1 - (x / .083) ** 2, 0, 1); return 1.028 + .070 * (e ** .5 * .75 + e * .25) * np.clip(e / .12, 0, 1) ** .5
THF = np.radians([0, 9, 17, 24, 30, 35, 47, 66, 90, 116]); THF = np.r_[-THF[:0:-1], THF]; THR_ = np.radians([0, 9, 17, 24, 30, 35, 47, 66, 90, 114, 133, 145, 150, 156, 163, 171, 180]); THR_ = np.r_[-THR_[-2:0:-1], THR_]
NECK = curve([(0, -.0880, 1.3370), (.034, -.0820, 1.3430), (.062, -.0620, 1.3580), (.083, -.0220, 1.3780), (.086, .0250, 1.3840), (.070, .0700, 1.3780), (.036, .0930, 1.3680), (0, .0980, 1.3640), (-.036, .0930, 1.3680), (-.070, .0700, 1.3780), (-.086, .0250, 1.3840), (-.083, -.0220, 1.3780), (-.062, -.0620, 1.3580), (-.034, -.0820, 1.3430)], 240, True)
# armhole, front edge from the strap down, then the back edge up: (degrees from the front, height)
AH = np.array([(92, 1.366), (72, 1.362), (67, 1.337), (64, 1.296), (65, 1.252), (68, 1.212), (75, 1.170), (86, 1.137), (95, 1.124), (104, 1.137), (112, 1.168), (117, 1.212), (119, 1.257), (118, 1.302), (110, 1.347)])
AO = np.array([(.264, .040, 1.362), (.250, .000, 1.341), (.232, -.032, 1.312), (.216, -.068, 1.284), (.191, -.092, 1.240), (.172, -.094, 1.203), (.163, -.066, 1.170), (.168, -.024, 1.138), (.181, .015, 1.117), (.172, .062, 1.120), (.167, .098, 1.150), (.180, .122, 1.195), (.205, .129, 1.245), (.228, .118, 1.292), (.248, .086, 1.336)])
INN = np.array([body(T1, np.array(rad(a)), np.array(z)) for a, z in AH]); LEFT = np.array([1, 1, 1.]); MIR = np.array([-1, 1, 1.])
def panel(T, th0, th1, zt, zb, nu, nv, seed, thick=.0035, bot=True):
    """Plate between a lower curve zb(th) and an upper curve given as 3-D points zt(u); the sides follow th0(v), th1(v)."""
    u = np.linspace(0, 1, nu)[:, None]; v = np.linspace(0, 1, nv)[None]; a, b = th0(v), th1(v); th = a + (b - a) * u; top = zt(u[:, 0])[:, None]; lo = zb(th); z = lo + (top - lo) * v; S = body(T, th, z); return S, th, z
# front plate: edges follow the armhole points 2..7, top follows the neck ring
fz = PchipInterpolator(np.linspace(0, 1, 6), rad(AH[[7, 6, 5, 4, 3, 2], 0])); fh = PchipInterpolator(np.linspace(0, 1, 6), AH[[7, 6, 5, 4, 3, 2], 1]); bz = PchipInterpolator(np.linspace(0, 1, 6), rad(AH[[9, 10, 11, 12, 13, 14], 0])); bh = PchipInterpolator(np.linspace(0, 1, 6), AH[[9, 10, 11, 12, 13, 14], 1])
def nearest_ring(th):
    a = np.arctan2(NECK[:, 0], CY - NECK[:, 1]) % (2 * pi); o = np.argsort(a); return np.stack([np.interp(th % (2 * pi), a[o], NECK[o, i], period=2 * pi) for i in range(3)], -1)
def breast(nu, nv, front=True):
    u = np.linspace(-1, 1, nu)[:, None]; v = np.linspace(0, 1, nv)[None]
    if front: e = fz(v); th = e * u; zs = fh(v); zc = arch1(e[:, :1] * u) * (1 - v) + 1.33 * v
    else: e = bz(v); th = pi + (pi - e) * u; zs = bh(v); zc = 0
    # height: at the edges the armhole's, in the middle spread evenly between arch and neck ring
    ring = nearest_ring(th[:, -1])[:, None]; w = np.clip((np.abs(u) - .55) / .45, 0, 1); w = w * w * (3 - 2 * w); zb = arch1(th[:, :1]) if front else arch2(th[:, :1]); zt = ring[..., 2]; zm = zb + (zt - zb) * v; ze = zb + (AH[2 if front else 14, 1] - zb) * (zs - zs[0, 0]) / (zs[0, -1] - zs[0, 0]); z = zm * (1 - w) + ze * w; S = body(T1, th, z)
    if not front: q = np.clip((np.abs(u) - .80) / .20, 0, 1) * np.clip((1.122 - z) / .02, 0, 1); S = S * (1 - q[..., None]) + body(T2, th, z, .0015) * q[..., None]                 # its free side edges lie on the tier below, no gap under the arm
    k = np.clip((v - .62) / .38, 0, 1) ** 2 * (1 - w); L = ring; S = S * (1 - k[..., None]) + (L + (S - S[:, -1:])) * k[..., None]; return S
def strap(nu, nv):
    """Shoulder strap from the neck ring to the inner edge of the wing; the coif lies on it."""
    o = curve(INN[[2, 1, 0, 14]], nu); a = np.arctan2(o[:, 0], CY - o[:, 1]); a[0] = np.arctan2(o[0, 0], CY - o[0, 1]); r = nearest_ring(np.linspace(rad(52), rad(128), nu)); t = np.linspace(0, 1, nv)[None, :, None]; S = r[:, None] * (1 - t) + o[:, None] * t; S[..., 2] += .006 * np.sin(pi * t[..., 0]); return S
def plates():
    n, m = (420, 300) if HI else (15, 8)
    for nm, fr, sd in (('Plate.front', True, 3), ('Plate.back', False, 13)):
        S = breast(n if fr else n, m if fr or HI else 7, fr); N = normals(S); N = N * np.sign((N * (S - [0, CY, 0])).sum()); S = S + N * np.asarray(dents(S, sd))[..., None] if HI else S; put(nm, out_from(*grid(S), [0, CY, 1.24]))
    th = (np.linspace(-rad(116), rad(116), 420) if HI else THF)[:, None]; v = np.linspace(0, 1, 160 if HI else 4)[None]; zb = arch2(th); S = body(T2, th, zb + (arch1(th) + .014 - zb) * v); N = normals(S); N *= np.sign((N * (S - [0, CY, 0])).sum()); S = S + N * np.asarray(dents(S, 23))[..., None] if HI else S; put('Tier.two', out_from(*grid(S), [0, CY, 1.1]))
    th = np.linspace(0, 2 * pi, 480 if HI else 18, endpoint=False)[:, None]; v = v if HI else np.array([[0, .5, 1.]]); S = body(T3, th, .938 + (arch2(th) + .010 - .938) * v); N = normals(S, True); N *= np.sign((N * (S - [0, CY, 0])).sum()); S = S + N * np.asarray(dents(S, 33))[..., None] if HI else S; put('Tier.three', out_from(*grid(S, True), [0, CY, 1.0]))
    S = strap(120 if HI else 5, 60 if HI else 2); put('Strap.L', out_from(*grid(S), [0, CY, 1.2]))
    k = 60 if HI else 10; a = np.linspace(0, 2 * pi, k, endpoint=False)[:, None]; r_ = np.array([(.955, .100, .082, 0.), (1.110, .112, .090, -.004), (1.150, .092, .084, .002), (1.290, .084, .080, .010), (1.345, .060, .050, .014)])[None]; put('Core', out_from(*grid(np.stack([r_[..., 1] * np.sin(a), CY + r_[..., 3] - r_[..., 2] * np.cos(a), r_[..., 0] * np.ones_like(a)], -1), True), [0, CY, 1.15]))        # dark inside of the armour: no gap shows the sky
    N_ = NECK[::1 if HI else 24]; q = [N_ * [.95, .95, 1] - [0, 0, .004]] + [np.c_[N_[:, 0] * f_, .040 + (N_[:, 1] - .005) * f_ * g_, z_ + (N_[:, 2] - 1.366) * e_] for f_, g_, z_, e_ in ((.62, .95, 1.350, .6), (.27, .8, 1.372, .2), (.25, .8, 1.452, 0))]; v, f = grid(np.stack(q, 1), True); nn = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); put('NeckPad', (v, f if nn[::3, 2].sum() > 0 else f[:, ::-1]))     # dark cloth from the ring to the neck
def edge(S, i): return S[i]
def trims():
    """Gold edges: round, about 2 cm wide as on the bitmap; the tier trims run into each other or under the arm trims, no free ends."""
    n = 260 if HI else 19; th = np.linspace(-rad(97), rad(97), n); e = np.clip((np.abs(th) - rad(84)) / rad(13), 0, 1); c = body(T1, th, arch1(th), .002 - .012 * e); put('Trim.arch1', bar(c, unit((c - [0, CY, 0]) * [1, 1, 0]), .0100, .0100))
    th = np.linspace(0, 2 * pi, 420, endpoint=False) if HI else THR_; q = np.abs(((th + pi) % (2 * pi)) - pi); x = np.abs(.15 * np.sin(th)); fl = np.clip((x - .070) / .040, 0, 1); fl = fl * fl * (3 - 2 * fl); w = np.clip((q - rad(80)) / rad(30), 0, 1)[:, None]; c = body(T2, th, arch2(th), .002 + .003 * fl) * (1 - w) + body(T1, th, arch2(th), .002 + .002 * fl) * w; put('Trim.arch2', bar(c + unit((c - [0, CY, 0]) * [1, 1, 0]) * (.0050 * fl)[:, None], unit((c - [0, CY, 0]) * [1, 1, 0]), .0098, .0105 + .0050 * fl, True))
    ts = THR_ if not HI else np.linspace(0, 2 * pi, 96, endpoint=False); qs = np.abs(((ts + pi) % (2 * pi)) - pi); ws = np.clip((qs - rad(80)) / rad(30), 0, 1)[:, None]; lip = body(T2, ts, arch2(ts), .001) * (1 - ws) + body(T1, ts, arch2(ts), .001) * ws; ins = body(T3, ts, arch2(ts) + .006, -.001); v, f = grid(np.stack([lip, ins], 1), True); x_ = v[f]; put('Tier.shelf', (v, f if np.cross(x_[:, 2] - x_[:, 0], x_[:, 3] - x_[:, 1])[:, 2].sum() < 0 else f[:, ::-1]))      # closes the gap under the edge of tier two
    c = NECK[::1 if HI else 15] + [0, 0, .003]; o = unit((c - [0, CY, 0]) * [1, 1, 0]) + [0, 0, .7]; put('Trim.neck', bar(c, o, .0112, .0112, True, None if HI else [(-1, 0), (-.5, .87), (.5, .87), (1, 0), (.5, -.87), (-.5, -.87)]))
    for nm, ix, w in (('Trim.armf.L', [0, 1, 2, 3, 4, 5, 6, 7, 8], .0092), ('Trim.armb.L', [8, 9, 10, 11, 12, 13, 14, 0], .0092)):
        c = curve(INN[ix], 160 if HI else 9); o = unit((c - [0, CY, 0]) * [1, 1, 0]); put(nm, bar(c + o * .0025, o, w, .0100))
    c = curve(AO, 300 if HI else 22, True); I = curve(INN, 300 if HI else 22, True); o = unit(c - I); put('Trim.wing.L', bar(c - o * .003, o, .0092, .0098, True))
def wing():
    n, m = (360, 90) if HI else (22, 3); I, O = curve(INN, n, True), curve(AO, n, True); t = np.linspace(0, 1, m)[None, :, None]; S = I[:, None] * (1 - t) + O[:, None] * t; h = np.sin(pi * t[..., 0]); mid = S.mean(0).mean(0); N = normals(S, True); c = I.mean(0) * .5 + O.mean(0) * .5
    sg = np.sign((N * (S - c)).sum()); N = N * sg; S = S - N * (.0055 * h)[..., None] * 1.0                              # stiff leaves, a little hollow
    if HI: S = S + N * np.asarray(dents(S, 43, .8))[..., None]
    v, f = grid(S, True); v, f = out_from(v, f, c); J = S - N * (.0040 if HI else .0105 * np.clip(t / .5, 0, 1)); vi, fi = grid(J[::1, ::(1 if HI else 2)], True); vi, fi = out_from(vi, fi, c); put('Wing.L', (v, f)); put('WingIn.L', (vi, fi[:, ::-1]))
    # the dark hollow behind the shoulder bone: from the inner edge inwards
    c0 = np.array([.098, .024, 1.262]); k = 60 if HI else 14; I = curve(INN, k, True); r = np.stack([I, c0 + (I - c0) * [.55, .80, .80] , c0 + (I - c0) * [.10, .42, .42]], 1); a = np.vstack([r.reshape(-1, 3), c0 - [.004, 0, 0]]); f = [(i * 3 + j, ((i + 1) % k) * 3 + j, ((i + 1) % k) * 3 + j + 1, i * 3 + j + 1) for i in range(k) for j in (0, 1)] + [(i * 3 + 2, ((i + 1) % k) * 3 + 2, 3 * k, 3 * k) for i in range(k)]; f = np.array(f); q = a[f]; nn = np.cross(q[:, 2] - q[:, 0], q[:, 1] - q[:, 0]); put('Niche.L', (a, f if (nn[:, 0]).sum() < 0 else f[:, ::-1]))
# ---------------------------------------------------------------- belt
def belt():
    B = np.array([(.9740, .1320, .1075, .1030), (.9680, .1420, .1165, .1110), (.9440, .1530, .1240, .1180), (.9180, .1655, .1328, .1270), (.9065, .1725, .1378, .1330), (.8985, .1720, .1373, .1325), (.8955, .1540, .1185, .1195)]); n = 480 if HI else 22; th = np.linspace(0, 2 * pi, n, endpoint=False)[:, None]
    s = np.linspace(0, 1, 90 if HI else 7); k = np.linspace(0, 1, len(B)); z, a, bf, bb = (PchipInterpolator(k, B[:, i])(s)[None] for i in range(4)); s_, c_ = np.sin(th), np.cos(th); b = np.where(c_ > 0, bf, bb); r = (np.abs(s_ / a) ** 2.25 + np.abs(c_ / b) ** 2.25) ** (-1 / 2.25); x = r * s_; y = CY - r * c_; fr = np.where(c_ > 0, np.exp(-(x / .062) ** 2), 0); z = z * np.ones_like(x) - fr * (.010 + .013 * s) + .006 * np.exp(-((np.abs(x) - .12) / .03) ** 2) * (1 - s); S = np.stack([x, y, z], -1)
    if HI:
        N = normals(S, True); N *= np.sign((N * (S - [0, CY, 0])).sum()); e = np.zeros(S.shape[:2]); sm = s[None]
        for c, w, h in ((.13, .045, .0022), (.50, .022, .0014), (.70, .05, .0018)): e = e + h * np.clip(1 - ((sm - c) / w) ** 2, 0, 1) ** .5
        U = arclen(S, 0); w = .0058 * np.sin(U / .0125 * pi); vv = arclen(S, 1); mid = vv[:, [int(len(s) * .32)]]
        for g in (w, -w): e = e + .0016 * np.clip(1 - (((vv - mid) - g) / .0028) ** 2, 0, 1) ** .5 * ((sm > .19) & (sm < .47))          # a plaited band
        S = S + N * (e + dents(S, 53, .5))[..., None]
    v, f = out_from(*grid(S, True), [0, CY, .94]); put('Belt', (v, f)); E = S[:, -1]; I = E * [.82, .82, 1] + [0, CY * .18, .010]; put('BeltIn', out_from(*grid(np.stack([E, I], 1), True), [0, CY, 1.4]))
    c = np.array([0, -.1300, .9060]); W, H_ = .0450, .0345; sq = lambda a, e: np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e], -1); bend = lambda p: p + np.stack([0 * p[..., 0], 2.0 * p[..., 0] ** 2 + .36 * p[..., 2], 0 * p[..., 0]], -1); a = np.linspace(0, 2 * pi, 160 if HI else 12, endpoint=False) + (0 if HI else pi / 12); q = sq(a, .40); nx = np.stack([W * q[:, 0], 0 * a, H_ * q[:, 1]], -1)
    R_ = [bend(nx * k + [0, -d, 0]) + c for k, d in ((1.0, -.010), (1.0, .0030), (.90, .0050), (.02, .0045))]; put('Knot.disc', out_from(*grid(np.stack(R_, 1), True), c + [0, .03, 0]))
    q = []; m = 260                                                                                 # two flat loops of cord, one lying, one standing, plaited through each other
    for ph, (sx, sz) in enumerate(((.74, .36), (.36, .74))):
        t = np.linspace(0, 2 * pi, m, endpoint=False) if HI else np.concatenate([np.radians([d_ - 14, d_ + 14]) + (0 if d_ % 180 else 0) for d_ in (45, 135, 225, 315)] + [np.radians([0, 90, 180, 270])]); t = np.sort(t % (2 * pi)); e = sq(t, .38); x_, z_ = W * sx * e[:, 0], H_ * sz * e[:, 1]; lift = .0024 * np.sign(x_ * z_ + 1e-9) * (1 if ph else -1) * np.clip(np.abs(x_ * z_) / (W * H_ * .10), 0, 1)
        q.append(bar(bend(np.stack([x_, -.0080 - lift, z_], -1)) + c, np.tile([0, -1., 0], (len(t), 1)), .0068, .0050, True, None if HI else [(-1, -.5), (0, 1), (1, -.5)]))
    put('Knot.lace', *q)
# ---------------------------------------------------------------- crown
CZ0, CZ1, CR = 1.5315, 1.5840, .1045
PR = [(0, .1150, 1.34), (45, .0800, 1.02), (90, .0740, .98), (135, .0780, 1.0), (180, .0860, 1.12), (225, .0750, .98), (270, .0790, 1.02), (315, .0830, 1.04)]          # angle, height over the band, width
def crown():
    n = 480 if HI else 24; th = np.linspace(0, 2 * pi, n, endpoint=False)[:, None]; K = [(CZ0, -.004), (CZ0, .0040), (CZ0 + .002, .0068), (CZ0 + .010, .0068), (CZ0 + .0125, .0016), (CZ1 - .0125, .0016), (CZ1 - .010, .0072), (CZ1 - .002, .0072), (CZ1, .0045), (CZ1, -.004)] if HI else [(CZ0, -.004), (CZ0, .0060), (CZ0 + .0110, .0060), (CZ0 + .0125, .0016), (CZ1 - .0125, .0016), (CZ1 - .0110, .0064), (CZ1, .0064), (CZ1, -.004)]
    ci = lambda r, th, z: np.stack([np.sin(th) * r, -np.cos(th) * r, z * np.ones_like(th)], -1)
    S = np.concatenate([ci(CR + d, th, z) for z, d in K], 1); 
    if HI: S = S + (noise(S, .0007, .012, 61))[..., None] * ci(1., th, 0)
    v, f = grid(S, True); m = [0, 0, 1.5577]; put('Crown.band', out_from(v, f, m)); I = np.concatenate([ci(CR - .004, th, z) for z in (CZ0, CZ1)], 1); v, f = out_from(*grid(I, True), m); put('Crown.in', (v, f[:, ::-1]))
    q = []
    for ang, h, w in PR:
        a0 = rad(ang); prof = np.array([(0, .92), (.05, .72), (.12, .56), (.50, .50), (.545, .56), (.575, .96), (.60, 1.0), (.95, 1.0), (.985, .95), (1.0, .84)]); hw = .0225 * w
        if HI: t = np.sort(np.r_[np.linspace(0, 1, 110), prof[:, 0]]); wd = PchipInterpolator(prof[:, 0], prof[:, 1])(t); x = np.linspace(-1, 1, 44)
        else: t = np.array([0, .12, .53, .59, .955, 1.0]); wd = np.array([.92, .57, .51, 1.0, 1.0, .84]); x = np.linspace(-1, 1, 2)
        d = .0074 * np.interp(t, [0, .50, .58, .95, 1.0], [.80, .72, 1.0, 1.0, .80])[None]                                    # blunt square heads, wider and thicker than the shaft
        ang_ = a0 + (x[:, None] * wd[None] * hw) / CR; lean = .009 * t ** 1.6; z = CZ1 - .002 + t * h * np.ones_like(ang_); r = CR + .001 + lean
        rh = np.hypot(x[:, None] * wd[None] * hw, (t - .775) * h); hole = .0060 * np.clip((rh / hw - .40) / .08, 0, 1) * np.clip((.74 - rh / hw) / .08, 0, 1)         # openwork round the stone
        def side(o, rr=0): e = rr * np.clip(1 - np.abs(x)[:, None] ** 4, 0, 1) * np.clip((t > .60) & (t < .86), .35, 1); return np.stack([np.sin(ang_) * (r + o + e - (hole if rr else 0)), -np.cos(ang_) * (r + o + e - (hole if rr else 0)), z], -1) if 1 else np.stack([np.sin(ang_) * (r + o + e), -np.cos(ang_) * (r + o + e), z], -1)
        A, B = side(d, .0018 if HI else 0), side(-d); c = A.mean((0, 1)); o_ = np.array([math.sin(a0), -math.cos(a0), 0]); fa = grid(A); fb = grid(B)
        for (v, f), s in ((fa, 1), (fb, -1)): x_ = v[f]; nn = np.cross(x_[:, 2] - x_[:, 0], x_[:, 3] - x_[:, 1]); q.append((v, f if (nn @ o_).sum() * s > 0 else f[:, ::-1]))
        for st in (np.stack([A[0], B[0]], 1), np.stack([A[-1], B[-1]], 1), np.stack([A[:, -1], B[:, -1]], 1)): v, f = grid(st); q.append(out_from(v, f, c))
        q[-1] = (q[-1][0], q[-1][1] if np.cross(q[-1][0][q[-1][1][0, 2]] - q[-1][0][q[-1][1][0, 0]], q[-1][0][q[-1][1][0, 3]] - q[-1][0][q[-1][1][0, 1]])[2] > 0 else q[-1][1][:, ::-1])
    put('Crown.prong', *q); q = []
    def bead(c, d, r, a, b):
        d = unit(np.asarray(d, float)); x = unit(np.cross([0, 0, 1.], d)); y = np.cross(d, x); u = np.linspace(0, 2 * pi, a, endpoint=False)[:, None]; w = np.linspace(0, pi / 2 * .98, b)[None]; w = w if HI else np.array([[0, rad(52)]]); S = c + r * (np.cos(u) * np.cos(w))[..., None] * x + r * (np.sin(u) * np.cos(w))[..., None] * y + r * np.sin(w)[..., None] * d; v, f = out_from(*grid(S, True), c - d * r)
        if HI: return v, f
        k = [i * b + b - 1 for i in range(a)]; cap = np.array([(k[0], k[i], k[i + 1], k[i + 1]) for i in range(1, a - 1)]); nn = np.cross(v[cap[0, 1]] - v[cap[0, 0]], v[cap[0, 2]] - v[cap[0, 0]]); return v, np.vstack([f, cap if nn @ d > 0 else cap[:, [0, 2, 1, 1]]])          # a round dome with a flat top
    np_ = 16
    for i in range(np_): a = 2 * pi * (i + .5) / np_; d = [math.sin(a), -math.cos(a), 0]; q.append(bead(np.array([d[0] * (CR + .0010), d[1] * (CR + .0010), 1.5577]), d, .0064, *((16, 6) if HI else (6, 2))))
    for ang, h, w in PR: a = rad(ang); d = [math.sin(a), -math.cos(a), 0]; t = .775; q.append(bead(np.array([d[0] * (CR + .0070 + .009 * t ** 1.6), d[1] * (CR + .0070 + .009 * t ** 1.6), CZ1 + t * h]), d, .0072 if ang else .0092, *((18, 7) if HI else (6, 2))))
    put('Pearl', *q)
# ---------------------------------------------------------------- coif: control net, rows from the top down, columns from the front edge to the back
EDGE = [(1.532, .079, -.0400), (1.498, .0815, -.0400), (1.460, .0790, -.0380), (1.420, .0720, -.0390), (1.385, .0780, -.0460)]
def coif():
    c4 = lambda a, b0, b1, z, e: [(e[0], e[1])] + [(a * math.sin(rad(t)), b0 * -math.cos(rad(t)) if t < 90 else b1 * -math.cos(rad(t))) for t in (88, 112, 136, 160, 180)]; R_ = []
    for z, a, bf, bb, e in ((1.612, .040, .046, .042, None), (1.596, .066, .076, .068, None), (1.572, .083, .099, .088, None), (1.532, .0915, .102, .0945, (.0800, -.0420)), (1.498, .0945, 0, .0960, (.0850, -.0400)), (1.460, .1020, 0, .0970, (.0800, -.0430)), (1.420, .1170, 0, .1050, (.0730, -.0490)), (1.394, .1240, 0, .1110, (.0820, -.0480))):
        cy = .002
        if e is None: q = [(a * math.sin(rad(t)), cy - (bf if t < 90 else bb) * math.cos(rad(t)), z) for t in (0, 40, 80, 115, 150, 180)]
        else: q = [(e[0], e[1], z)] + [(a * math.sin(rad(t)), cy - .4 * bb * math.cos(rad(t)) if t < 90 else cy - bb * math.cos(rad(t)), z) for t in (84, 108, 132, 157, 180)]
        R_.append(q)
    R_.append([(.0930, -.0540, 1.3690), (.1230, -.0160, 1.3800), (.1290, .0260, 1.3800), (.1260, .0640, 1.3660), (.0680, .1120, 1.3440), (0, .1220, 1.3380)]); R_.append([(.1010, -.0530, 1.3380), (.1160, -.0180, 1.3520), (.1180, .0250, 1.3540), (.1200, .0720, 1.3240), (.0640, .1160, 1.2920), (0, .1270, 1.2660)]); return np.array(R_)
def coif_surface(n, m, m0=2):
    """rows m (bottom part, from the brow band down), columns 2n+1 from his right edge round the back to his left edge."""
    C_ = coif()[m0:]; k = np.linspace(0, 1, 6); half = CubicSpline(k, C_, axis=1, bc_type='natural')(np.linspace(0, 1, n + 1)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=2).mean(1))]; S = PchipInterpolator(d, half, axis=0)(np.linspace(0, d[-1], m)); S = np.concatenate([S[:, :0:-1] * 0 + S[:, ::-1][:, :-1][:, ::1] * MIR if 0 else (S * MIR), S[:, ::-1][:, 1:]], 1); return S.transpose(1, 0, 2)
def wrinkle(S):
    """A few long folds where the mail gathers on neck and shoulders."""
    z = S[..., 2]; a = np.arctan2(S[..., 0], -S[..., 1] + .01); k = np.clip((1.47 - z) / .07, 0, 1) * np.clip((z - 1.262) / .09, .15, 1); return k * (.0042 * np.sin(a * 7.3 + .6) + .0030 * np.sin(a * 12.1 + 2.1 + 9 * z)) * (np.abs(a) > .9)
def mail_coif():
    C_ = coif_surface(170 if HI else 10, 190 if HI else 9, 3); N = normals(C_); c = np.array([0, 0, 1.45]); N *= np.sign((N * (C_ - [0, 0, 1.40])).sum()); S = C_ + N * wrinkle(C_)[..., None] if HI else C_ + N * wrinkle(C_)[..., None]
    if HI: N2 = normals(S); N2 *= np.sign((N2 * N).sum()); S0 = S; S = ring_mail(S, N2, False)
    v, f = grid(S); q = v[f]; nn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); nr = N[:-1, :-1].reshape(-1, 3); f = f if (nn * nr).sum() > 0 else f[:, ::-1]; put('Coif', (v, f)); I = (S0 if HI else S) - N * .0050; a, b = (4, 4) if HI else (2, 2); I = I[::a][:, ::b]; vi, fi = grid(I); q = vi[fi]; nn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); nr = N[::a][:, ::b][:-1, :-1].reshape(-1, 3); put('CoifIn', (vi, fi if (nn * nr).sum() < 0 else fi[:, ::-1])); E = []
    J = (S0 if HI else S) - N * .0050
    for r, d in ((np.stack([S[0], J[0]], 1), S[0] - S[1]), (np.stack([S[-1], J[-1]], 1), S[-1] - S[-2]), (np.stack([S[:, -1], J[:, -1]], 1), S[:, -1] - S[:, -2])): ve, fe = grid(r); q = ve[fe]; nn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); E.append((ve, fe if (nn * d[fe[:, 0] // 2]).sum() > 0 else fe[:, ::-1]))
    put('CoifEdge', *E); D = coif()[:4]; n = 60 if HI else 12; t = np.linspace(0, 2 * pi, n * (4 if HI else 1), endpoint=False); a = np.abs(((t + pi) % (2 * pi)) - pi); sg = np.where(((t + pi) % (2 * pi)) - pi < 0, -1, 1); g = np.array([0, 40, 80, 115, 150, 180.]) / 180 * pi; S = np.stack([np.stack([np.interp(a, g, D[i, :, 0]) * sg, np.interp(a, g, D[i, :, 1]), np.full(len(t), D[i, 0, 2])], -1) for i in range(3)], 1)
    if HI: S = PchipInterpolator([0, 1, 2], S, axis=1)(np.linspace(0, 2, 50)); N = normals(S, True); N *= np.sign((N * (S - [0, 0, 1.5])).sum()); S = ring_mail(S, N)
    v, f = out_from(*grid(S, True), [0, 0, 1.5]); k = S.shape[1]; tip = len(v); v = np.vstack([v, [0, 0, 1.6170]]); f = np.vstack([f, [(tip, i * k, ((i + 1) % len(t)) * k, ((i + 1) % len(t)) * k) for i in range(len(t))]]); q = v[f[-len(t):]]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); f[-len(t):] = f[-len(t):] if nn[:, 2].sum() > 0 else f[-len(t):][:, ::-1]; put('Dome', (v, f))
# ---------------------------------------------------------------- skirt of mail
FOLD = [(-166, 17, 1.0), (-135, 14, .75), (-104, 18, .95), (-70, 15, .72), (-38, 16, .85), (-4, 16, .62), (33, 18, .85), (68, 14, .72), (101, 17, .92), (133, 15, .78), (163, 13, .95)]
def skirt_surface(n, m, wide=False):
    """wide: the cloth's real width, for the solver only. The stand shows it narrower, in deep folds, as on the bitmap; a step needs the width."""
    t = np.linspace(0, 1, m)[None]; th = np.linspace(0, 2 * pi, n, endpoint=False)[:, None]; K = np.array([(0, .1500, .1150, .1160), (.06, .1550, .1190, .1180), (.18, .1660, .1260, .1190), (.30, .1790, .1440, .1210), (.42, .1920, .1640, .1300), (.56, .2050, .1850, .1550), (.68, .2160, .2030, .1960), (.80, .2280, .2220, .2530), (.88, .2390, .2480, .2980), (1, .2620, .3000, .3550)] if not wide else [(0, .1500, .1150, .1160), (.06, .1570, .1220, .1230), (.18, .1690, .1370, .1390), (.42, .1960, .1900, .2000), (.68, .2200, .2350, .2650), (.88, .2400, .2750, .3200), (1, .2620, .3000, .3550)]); a, bf, bb = (PchipInterpolator(K[:, 0], K[:, i])(t) for i in (1, 2, 3)); s, c = np.sin(th), np.cos(th); b = np.where(c > 0, bf, bb); b = bb + (bf - bb) * (.5 + .5 * np.tanh(3 * c)); r = (np.abs(s / a) ** 2.15 + np.abs(c / b) ** 2.15) ** (-1 / 2.15); g = 0
    for a0, w, h in FOLD: d = (np.degrees(th) - a0 + 180) % 360 - 180; g = g + h * (np.exp(-(d / w * 1.5) ** 2) - .28)
    A = (.0400 + .0140 * np.sin(pi * np.clip(t / .9, 0, 1))) * np.clip(t - .02, 0, 1) ** .72; r = r + A * g * (.8 + .35 * np.clip(-c, 0, 1)); zt = .905 - .010 * np.where(c > 0, c, 0); zb = .060 + .012 * np.clip(-c, 0, 1) + .004 * np.sin(3 * th + 1); return np.stack([r * s, .012 - r * c, zt + (zb - zt) * t], -1)
def skirt():
    n, m = (720, 400) if HI else skel.SKN; S = skirt_surface(n, m); N = normals(S, True); N *= np.sign((N * (S - [0, CY, 0])).sum()); T = ring_mail(S, N) if HI else S; v, f = out_from(*grid(T, True), np.array([0, CY, .5])); put('Skirt', (v, f)); a, b = (6, 8) if HI else (2, 1)
    c_ = np.array([0, CY, 0]); q_ = (S - c_) * [1, 1, 0]; l_ = np.linalg.norm(q_, axis=-1); m_ = np.min([np.roll(l_, k, 0) for k in (-2, -1, 0, 1, 2)], 0) if not HI else l_; IN = S + q_ * ((np.minimum(l_ - .013, m_ - .004) - l_) / l_)[..., None]      # the game's lining runs inside the folds, never through them
    I = (S - N * .0065); I = I[::a][:, ::b] if HI else np.concatenate([S[::2, [5]] * [.03, .03, 1] + [0, CY * .97, 0], IN[::2][:, [5, 7, 9]]], 1); vi, fi = out_from(*grid(I, True), np.array([0, CY, .5])); fi = fi[:, ::-1]; put('SkirtIn', (vi, fi)); L_ = (S - N * .0065 if HI else IN)[:, -1]; L_ = L_ if HI else np.where(np.arange(n)[:, None] % 2 == 0, L_, (np.roll(L_, 1, 0) + np.roll(L_, -1, 0)) / 2); E = np.stack([T[:, -1], L_], 1); v, f = grid(E, True); q = v[f]; nn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); put('SkirtEdge', (v, f if nn[:, 2].sum() < 0 else f[:, ::-1]))
# ---------------------------------------------------------------- arm: mail sleeve and steel cuff
J = skel.J
def frame(a, b, front): z = unit(b - a); y = -unit(np.asarray(front, float) - z * (np.asarray(front, float) @ z)); x = np.cross(z, y); return a, x, y, z        # z along the limb, -y front, x to his left (outside)
def sleeve():
    o, x, y, z = frame(J['shoulder'], J['elbow'], (0, -1, 0)); L = np.linalg.norm(J['elbow'] - J['shoulder']); n, m = (300, 240) if HI else (12, 10); a = np.linspace(0, 2 * pi, n, endpoint=False)[:, None]; t = np.linspace(0, 1, m)[None]; ou = np.cos(a); fr = -np.sin(a)
    top = L * (.022 + .052 * np.sin(2 * a + 1.0) + .040 * np.sin(3 * a + 2.2) + .020 * np.sin(5 * a) - .03 * (.5 - .5 * ou) ** 1.4); end = L * (.848 + .050 * np.cos(a + 2.4) + .034 * np.sin(3 * a + .5)); s = top + (end - top) * t; q = s / L; r = np.interp(q.ravel(), [-.08, 0, .10, .24, .42, .6, .9], [.0290, .0318, .0330, .0345, .0362, .0365, .0375]).reshape(q.shape); ap = 1.16; fold = .0022 * np.sin(2 * a + 7 * q) + (.0018 + .0098 * (1 - 2 * np.abs(np.sin(pi * 2.30 * q + .75 * np.sin(a + .6) - .5)) ** 1.25)) * np.clip((q - .08) / .14, 0, 1) * np.clip((.95 - q) / .22, 0, 1)          # heavy mail sags in rolls down the arm
    fold = fold; inn = np.clip((.16 - q) / .22, 0, 1) ** 1.3 * .006
    S = o + x * ((r + fold) * ou - inn)[..., None] + y * ((r * ap + fold) * -fr * 1.0 * -1 * -1)[..., None] + z * s[..., None]; N = normals(S, True); ax = o + z * s[..., None]; N *= np.sign((N * (S - ax)).sum()); T = ring_mail(S, N) if HI else S; v, f = grid(T, True); v, f = out_from(v, f, ax[f[:, 0] // m, f[:, 0] % m] if 0 else ax.reshape(-1, 3)[f[:, 0]]); put('Sleeve.L', (v, f)); I = S - N * .0045; ax_ = (o + z * s[..., None])[:, [7]]; I = I[::4, ::8] if HI else np.concatenate([(o + z * (s[:, [0]] + .010)[..., None]) * .55 + I[:, [0]] * .45, ax_ + (I[:, [7]] - ax_) * .60, I[:, [9]]], 1); w = I.reshape(-1, 3); vi, fi = grid(I, True); axi = (ax * np.ones_like(S))[::4, ::8] if HI else (ax * np.ones_like(S))[:, [0, 7, 9]]; vi, fi = out_from(vi, fi, axi.reshape(-1, 3)[fi[:, 0]]); put('SleeveIn.L', (vi, fi[:, ::-1])); E = []
    for j, g in ((0, 1), (-1, -2)): r_ = np.stack([T[:, j], (S - N * .0045)[:, j]], 1); v, f = grid(r_, True); q_ = v[f]; nn = np.cross(q_[:, 2] - q_[:, 0], q_[:, 3] - q_[:, 1]); d = (S[:, j] - S[:, g])[f[:, 0] // 2]; E.append((v, f if (nn * d).sum() > 0 else f[:, ::-1]))
    put('SleeveEdge.L', *E)
def cuff():
    o, x, y, z = frame(J['elbow'], J['wrist'], (0, -1, 0)); L = np.linalg.norm(J['wrist'] - J['elbow']); n = 260 if HI else 14; a = np.linspace(0, 2 * pi, n, endpoint=False)[:, None]; bk = np.clip(np.sin(a), 0, 1)       # back = elbow point side
    K = np.array([(.070, .0620, .0600, .042), (.22, .0520, .0505, .023), (.42, .0430, .0420, .006), (.66, .0385, .0385, 0), (.84, .0385, .0385, 0), (.960, .0450, .0450, 0)]); t = np.linspace(0, 1, 120 if HI else 5)[None]; k = np.linspace(0, 1, 6); q, ra, rb, ex = (PchipInterpolator(k, K[:, i])(t) for i in range(4)); s = L * (q - .05 * bk ** 3 * (1 - t) ** 2 * 0 + .10 * np.clip(np.cos(a), 0, 1) * 0); R_ = ra + (ex * bk ** 3.0); S = o + x * (R_ * np.cos(a) * 1.0)[..., None] + y * ((rb + ex * bk ** 2.4) * np.sin(a))[..., None] + z * (s * np.ones_like(a))[..., None]
    ax = (o + z * s[..., None]) * np.ones_like(S); N = normals(S, True); N *= np.sign((N * (S - ax)).sum())
    if HI: S = S + N * np.asarray(dents(S, 73, .7))[..., None]; r = np.clip(1 - np.abs(np.sin(a) - 1) / .06, 0, 1) * .0018; S = S + N * r[..., None]
    v, f = grid(S, True); v, f = out_from(v, f, ax.reshape(-1, 3)[f[:, 0]]); put('Cuff.L', (v, f)); I = S - N * .0040; vi, fi = grid(I[:, ::(8 if HI else 2)], True); vi, fi = out_from(vi, fi, ax[:, ::(8 if HI else 2)].reshape(-1, 3)[fi[:, 0]]); put('CuffIn.L', (vi, fi[:, ::-1]))
    for j, nm, w in ((0, 'Trim.elbow.L', .0088), (-1, 'Trim.wrist.L', .0088)): c = S[:, j] - N[:, j] * .002; o_ = unit(S[:, j] - ax[:, j]) + (z * (-1 if j == 0 else 1)) * .5; put(nm, bar(c, o_, w, .0090, True, None if HI else [(-1, -.3), (-.5, .8), (.5, .8), (1, -.3)]))
    c = o + z * L * .45; r = [(o + z * L * u + x * (ru * np.cos(a)) + y * (ru * np.sin(a))) for u, ru in ((.45, .0395), (.45, .001))]; k = 12; aa = np.linspace(0, 2 * pi, k, endpoint=False); d = np.vstack([c + np.outer(np.cos(aa), x) * .040 + np.outer(np.sin(aa), y) * .040, c]); g = np.array([(i, (i + 1) % k, k) for i in range(k)]); put('Plug.cuff.L', (np.vstack([d, d + z * .012]), np.vstack([g, g[:, ::-1] + k + 1])))
# ---------------------------------------------------------------- legs under the mail, shoes
def legs():
    h, kn, an = J['hip'], J['knee'], J['ankle']; k = 24 if HI else 6; a = np.linspace(0, 2 * pi, k, endpoint=False)
    for nm, p, q, r in (('Leg.shin.L', kn, an, (.028, .040, .036)),):
        S = np.stack([p + (q - p) * t + np.c_[np.cos(a) * r_, np.sin(a) * r_, 0 * a] for t, r_ in zip((.06, .40, 1.03), r)], 1); v, f = grid(S, True); ax = np.stack([p + (q - p) * t for t in (0, .45, 1.0)]); put(nm, out_from(v, f, ax[f[:, 0] % 3]))
def staff():
    """Staff space: origin at the grip, +Z along the shaft; the head is turned 30 degrees about the shaft as in the native views."""
    G = 1.045; q = []; z = lambda h: h - G; n = 40 if HI else 8
    def lathe(rows, k, name, cap=(True, True), rot=0, wob=0):
        r = np.array(rows, float)
        if HI: d = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]; t = np.unique(np.r_[np.linspace(0, d[-1], max(24, int(d[-1] / .0025))), d]); r = np.c_[np.interp(t, d, r[:, 0]), np.interp(t, d, r[:, 1])]
        a = np.linspace(0, 2 * pi, k, endpoint=False)[:, None] + rot; S = np.stack([r[None, :, 0] * np.cos(a), r[None, :, 0] * np.sin(a), z(r[None, :, 1]) * np.ones_like(a)], -1)
        if HI and wob: N = normals(S, True); S = S + N * (noise(S * [1, 1, .18], wob, .011, 81) + noise(S, wob * .6, .03, 82))[..., None] * np.sign((N * (S * [1, 1, 0])).sum())
        v, f = grid(S, True); ax = np.stack([0 * r[:, 0], 0 * r[:, 0], z(r[:, 1])], 1); f = f if (np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]) * (v[f].mean(1) * [1, 1, 0])).sum() > 0 else f[:, ::-1]; return v, f
    put('Staff.wood', lathe([(.0190, .060), (.0200, .40), (.0195, .75), (.0203, 1.045), (.0190, 1.262)], 36 if HI else 7, 'w', wob=.0011))
    put('Staff.foot', lathe([(.0005, .001), (.021, .001), (.0265, .012), (.0265, .046), (.0195, .058), (.0195, .070), (.0320, .075), (.0385, .083), (.0385, .127), (.0320, .136), (.0170, .141)] if HI else [(.0005, .001), (.0255, .001), (.0265, .048), (.0195, .064), (.0385, .081), (.0385, .130), (.0170, .141)], 48 if HI else 8, 'f'))
    brl = lambda a0, a1: [(.0290, a0), (.0370, a0 + .0045), (.0392, a0 + .0140), (.0392, a1 - .0140), (.0370, a1 - .0045), (.0290, a1)]                  # clean barrels
    put('Staff.bead', lathe([(.0165, 1.2440), (.0250, 1.2470)] + brl(1.2500, 1.3300) + [(.0225, 1.3320), (.0225, 1.3370)] + brl(1.3390, 1.4140) + [(.0230, 1.4170), (.0195, 1.4300), (.0195, 1.4480), (.0250, 1.4560), (.0250, 1.4720), (.0290, 1.4880), (.0420, 1.5070), (.0440, 1.5160), (.0360, 1.5190)] if HI else [(.0165, 1.2460), (.0300, 1.2500), (.0395, 1.2610), (.0395, 1.3200), (.0235, 1.3345), (.0395, 1.3490), (.0395, 1.4040), (.0215, 1.4190), (.0210, 1.4500), (.0290, 1.4880), (.0445, 1.5120), (.0360, 1.5190)], 48 if HI else 9, 'b'))
    cr = rad(skel.CRES); d = np.array([math.cos(cr), math.sin(cr), 0]); q = []; m = 85 if HI else 7
    up_ = [(0, 0), (.045, .010), (.078, .036), (.0955, .070), (.1005, .106), (.0965, .146), (.0835, .188)]; dn = [(0, 0), (.045, -.008), (.078, -.030), (.0960, -.064), (.1005, -.100), (.0970, -.138), (.0890, -.172)]          # two crescents back to back, broad in the middle, blunt ends
    for pr, zc, sg in ((up_, 1.4790, 1), (dn, 1.4500, -1)):
        h_ = np.array(pr); g_ = np.vstack([h_[:0:-1] * [-1, 1], h_]); c = curve(g_[:, :1] * d + np.c_[g_[:, 1] * 0, g_[:, 1] * 0, z(zc) + g_[:, 1]], 2 * m - 1); u = np.abs(np.linspace(-1, 1, 2 * m - 1)); w = np.interp(u, [0, .18, .42, .7, 1], [.0205, .0195, .0168, .0140, .0085]); mid = np.array([0, 0, z(zc + sg * .105)]); q.append(bar(c, unit(c - mid), w * .92, w, False, [(-1, 0), (-.5, .87), (.5, .87), (1, 0), (.5, -.87), (-.5, -.87)], ends=True))
    put('Staff.horn', *q); e = [(.0030, 1.5180), (.0300, 1.5270), (.0440, 1.5460), (.0515, 1.5720), (.0500, 1.5980), (.0410, 1.6240), (.0260, 1.6430), (.0110, 1.6560), (.0006, 1.6640)] if HI else [(.0030, 1.5180), (.0420, 1.5420), (.0515, 1.5760), (.0450, 1.6150), (.0250, 1.6440), (.0006, 1.6640)]; v, f = lathe(e, 9 if not HI else 72, 'c')
    if HI: a = np.arctan2(v[:, 1], v[:, 0]); k = np.cos((a % (2 * pi / 9)) - pi / 9) ; h = np.hypot(v[:, 0], v[:, 1]); v[:, :2] *= (1 / np.maximum(k, .9) * math.cos(pi / 9) * .5 + .5 * 1.0)[:, None]        # broad worn facets
    put('Staff.crystal', (v, f))
if __name__ == '__main__':
    for g in (plates, trims, wing, belt, crown, mail_coif, skirt, sleeve, cuff, legs, staff): g()
    np.savez_compressed(P / f'work/s_parts_{LV}.npz', names=np.array(list(out)), **{n + '_v': v for n, (v, f) in out.items()}, **{n + '_f': f for n, (v, f) in out.items()}); print({n: len(f) for n, (v, f) in out.items()}, sum(len(f) for v, f in out.values()))
