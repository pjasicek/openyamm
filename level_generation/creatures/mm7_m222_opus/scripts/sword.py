"""Her scimitar: broad curved blade with the small hooked notch near the tip, brass basket hilt with a steel shell round the fist, ball-ended quillons. Own axes: origin in the middle of
the grip, +z along the blade, +x the cutting edge and the knuckles, y across. sword(hi) -> name: (V, triangles), every part closed. python sword.py -> work/clay/sword.png and the clearance to the fist."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator as PI
from shapes import *
GOLD, STEEL, LEATHER = (.55, .36, .09), (.42, .42, .46), (.10, .055, .035); COL = {'blade': STEEL, 'shell': STEEL, 'hilt': GOLD, 'grip': LEATHER}
S0, LB = .054, .625                                         # where the blade leaves the guard, length along its middle line
def out(V, F):
    """Triangles of a closed piece, all looking outwards."""
    T = tri(F); a = V[T]; return (V, T if (a[:, 0] * np.cross(a[:, 1], a[:, 2])).sum() > 0 else T[:, ::-1])
def loft(R, cap=True):
    """Rings (m, n, 3) joined to a closed skin."""
    m, n = R.shape[:2]; V = R.reshape(-1, 3); F = grid(m, n, True); V = np.vstack([V, R[0].mean(0), R[-1].mean(0)]); c = m * n; F += [(c, (i + 1) % n, i) for i in range(n)] + [(c + 1, (m - 1) * n + i, (m - 1) * n + (i + 1) % n) for i in range(n)]; return out(V, F)
def middle(s):
    """Middle line of the blade and its direction: straight out of the hilt, then bending back towards the tip."""
    q = np.linspace(0, 1, 400); a = np.radians(66) * ss(.06, 1.08, q) ** 1.05; d = np.c_[-np.sin(a), 0 * q, np.cos(a)]; C = np.vstack([[0, 0, 0], np.cumsum((d[1:] + d[:-1]) / 2, 0) * LB / 399]) + [0, 0, S0]; f = lambda A: np.stack([np.interp(s, q, A[:, i]) for i in range(3)], -1); return f(C), unit(f(d))
def tip(): return middle(np.array([1.]))[0][0]
def blade(hi):
    s = np.unique(np.r_[np.linspace(0, .994, 90), [.795, .800, .806, .812]]) if hi else np.array([0, .16, .32, .47, .60, .70, .775, .797, .812, .88, .945, .985]); C, d = middle(s); n = np.c_[d[:, 2], 0 * s, -d[:, 0]]
    e = PI([0, .10, .35, .62, .76, .88, .95, 1], [.0155, .0165, .0195, .0245, .0265, .0225, .0150, .0010])(s); b = PI([0, .10, .35, .62, .795], [.0150, .0150, .0175, .0215, .0225])(np.minimum(s, .795)); hook = (s >= .79) & (s < .803); b = np.where(hook, .0290, b); b = np.where(s >= .803, PI([.803, .88, .95, 1], [.0135, .0105, .0060, .0004])(np.clip(s, .803, 1)), b)
    t = np.interp(s, [0, .6, .8, 1], [.0032, .0026, .0021, .0008]); w = [(1., 0.), (.45, 1.), (-.55, .95), (-1., .55)]; pts = lambda q, h: C + n * np.where(q > 0, q * e, q * b)[:, None] + np.outer(t * h, [0, 1., 0])
    if hi: w = [(1., 0.), (.80, .42), (.58, .86), (.50, 1.), (.0, 1.), (-.42, .98), (-.50, .60), (-.72, .60), (-.80, .98), (-.94, .90), (-1., .5)]      # hollow line along the back
    P_ = [pts(np.full(len(s), q), h) for q, h in w] + [pts(np.full(len(s), q), -h) for q, h in w[:0:-1]]; R = np.stack(P_, 1); m, k = R.shape[:2]; V = np.vstack([R.reshape(-1, 3), tip(), R[0].mean(0)]); c = m * k; return out(V, grid(m, k, True) + [(c, (m - 1) * k + i, (m - 1) * k + (i + 1) % k) for i in range(k)] + [(c + 1, (i + 1) % k, i) for i in range(k)])
def lathe_(rows, n, ry=1., x0=0.): a = np.arange(n) * 2 * np.pi / n; return loft(np.array([np.c_[x0 + r * np.cos(a), ry * r * np.sin(a), np.full(n, z)] for z, r in rows]))
def ball(c, r, n, m): t = np.linspace(.16, np.pi - .16, m); a = np.arange(n) * 2 * np.pi / n; return loft(np.array([np.c_[r * np.sin(q) * np.cos(a), r * np.sin(q) * np.sin(a), np.full(n, r * np.cos(q))] for q in t]) + np.asarray(c))
def bar(P_, r, hi, n=6): C = curve(P_, 40 if hi else n); V, F = tube(C, np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(r)), r), 12 if hi else 4, up=[0, 1., 0]); return out(V, F)
SH = np.array([(.016, .0505, .0265), (.042, .0480, .0300), (.0600, .0230, .0275), (.0590, -.0130, .0205), (.0450, -.0480, .0125), (.0120, -.0690, .0080)])      # shell from guard to pommel: x, z, half width
def shell(hi):
    """The steel guard over the knuckles, a broad plate that narrows to the pommel, bent round the fist; in front a raised brass edge (painted)."""
    m, n = (60, 25) if hi else (7, 5); q = np.linspace(0, 1, m); f = CubicSpline(np.r_[0, np.cumsum(np.linalg.norm(np.diff(SH[:, :2], axis=0), axis=1))] / np.linalg.norm(np.diff(SH[:, :2], axis=0), axis=1).sum(), SH); D = f(q); u = np.linspace(-1, 1, n); T = unit(np.c_[f(q, 1)[:, 0], f(q, 1)[:, 1]]); N = np.c_[-T[:, 1], T[:, 0]]; N = N * np.sign((N * (D[:, :2] - [.0, 0])).sum(1).sum() + 1e-9); X = np.zeros((2, m, n, 3)); bend = -.30 * (u[None] * D[:, 2:3]) ** 2 / .03 * np.interp(q, [0, .2, 1], [.3, 1., .6])[:, None]
    for k, h in enumerate((.0014, -.0010)):
        g = h + bend + ((.0011 * ss(.82, .90, np.abs(u))[None] + .0010 * np.exp(-(u[None] / .07) ** 2)) if hi and k == 0 else 0); X[k] = np.stack([D[:, :1] + N[:, :1] * g, u[None] * D[:, 2:3], D[:, 1:2] + N[:, 1:2] * g], -1)
    V = X.reshape(-1, 3); F = grid(m, n); M = m * n; ed = [r * n for r in range(m)] + [(m - 1) * n + c for c in range(1, n)] + [r * n + n - 1 for r in range(m - 2, -1, -1)] + list(range(n - 2, -1, -1)); E = {(a, b) for x in F for a, b in zip(x, x[1:] + x[:1])}; F = F + [tuple(M + i for i in x[::-1]) for x in F] + [(b, a, M + a, M + b) if (a, b) in E else (a, b, M + b, M + a) for a, b in zip(ed, ed[1:])]; return out(V, F)
def hilt(hi):
    n = 32 if hi else 8; P_ = [lathe_([(-.0545, .0105), (-.0600, .0150), (-.0680, .0168), (-.0760, .0150), (-.0820, .0095), (-.0860, .0060), (-.0900, .0052)] if hi else [(-.0520, .0115), (-.0610, .0158), (-.0750, .0155), (-.0880, .0060)], n)]
    a = np.arange(n) * 2 * np.pi / n; ov = lambda z, k: np.c_[.006 + (.0360 * k) * np.cos(a), .0275 * k * np.sin(a), np.full(n, z)]; P_.append(loft(np.array([ov(.0475, .92), ov(.0495, 1.), ov(.0525, 1.), ov(.0565, .62)] if hi else [ov(.0480, 1.), ov(.0530, 1.), ov(.0570, .60)])))      # cross plate
    r = [.0052, .0046, .0040]; P_ += [bar([(-.024, 0, .0510), (-.040, 0, .0510), (-.054, 0, .0560), (-.061, 0, .0660)], r, hi, 4), ball((-.0615, 0, .0690), .0088, 16 if hi else 6, 12 if hi else 4), bar([(.036, 0, .0520), (.052, 0, .0560), (.062, 0, .0650)], r, hi, 3), ball((.0640, 0, .0675), .0078, 16 if hi else 6, 12 if hi else 4)]      # quillons
    for s in (1, -1): P_.append(bar([(.004, s * .0265, .0500), (.022, s * .0440, .0380), (.036, s * .0490, .0120), (.045, s * .0420, -.0160), (.049, s * .0250, -.0400), (.036, s * .0090, -.0590)], [.0034, .0034, .0030, .0034], hi, 6))      # side bars of the basket
    P_ += [lathe_([(z - .0035, .0120), (z - .002, .0142), (z + .002, .0142), (z + .0035, .0120)], n) for z in (-.0480, .0440)] if hi else []; return join_(P_)
def spar(P_, r, n, cap):
    """a thin bar with three sides, for the far levels; its ends are open where they lie inside another part"""
    C = curve(P_, n); V, F = tube(C, np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r), 3, up=[0, 1., 0], cap=(True, True)); V, F = out(V, F); return V, F if cap else F[(F < 3 * n).all(1)]
SIDE = lambda s: [(.004, s * .0265, .0500), (.022, s * .0440, .0380), (.036, s * .0490, .0120), (.045, s * .0420, -.0160), (.049, s * .0250, -.0400), (.036, s * .0090, -.0590)]
def hilt_far(l):
    """levels 1 to 3: pommel, cross plate, one bar for both quillons, levels 1 and 2 also the side bars; nothing floats"""
    n = {1: 5, 2: 4, 3: 4}[l]; P_ = [lathe_([(-.0540, .0120), (-.0700, .0180), (-.0885, .0060)] if l == 1 else [(-.0535, .0140), (-.0730, .0185)], n), lathe_([(.0470, .0345), (.0560, .0300)], n if l < 3 else 3, .76, .006), spar([(-.063, 0, .0700), (-.050, 0, .0540), (0, 0, .0510), (.050, 0, .0550), (.066, 0, .0690)], [.0100, .0065, .0070, .0065, .0095], {1: 5, 2: 4, 3: 3}[l], True)]
    if l > 1: P_[0][0][-1, 2] = -.0880                    # the pommel ends in a point
    if l < 3: P_ += [spar(SIDE(s), [.0045] * 4, {1: 4, 2: 3}[l], False) for s in (1, -1)]
    return join_(P_)
def shell_far(l):
    """levels 2 and 3: the guard over the knuckles as two flat strips back to back, down to the pommel"""
    q = {2: np.array([0, .22, .45, .72, 1.]), 3: np.array([0, .30, .62, 1.])}[l]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(SH[:, :2], axis=0), axis=1))]; f = CubicSpline(L / L[-1], SH); D = f(q); T = unit(f(q, 1)[:, :2]); N = np.c_[-T[:, 1], T[:, 0]]; N = N * np.sign((N * D[:, :2]).sum() + 1e-9); X = [np.stack([D[:, 0] + N[:, 0] * h, y * D[:, 2], D[:, 1] + N[:, 1] * h], -1) for h in (.0014, -.0010) for y in (-1, 1)]; m = len(q); V = np.vstack(X); F = []
    for k, w in ((0, 1), (2 * m, -1)):
        for i in range(m - 1): a, b, c, d = k + i, k + i + 1, k + m + i, k + m + i + 1; F += [(a, c, d), (a, d, b)] if w > 0 else [(a, d, c), (a, b, d)]
    F = np.array(F); t = V[F[0]]; n = np.cross(t[1] - t[0], t[2] - t[0]); F = F if n @ [N[0, 0], 0, N[0, 1]] > 0 else F[:, ::-1]; return V, F
def grip_far(l): V, F = lathe_([(-.055, .0125), (.050, .0125)], 5 if l == 1 else 4, .95); return V, F[(F < (10 if l == 1 else 8)).all(1)]      # its ends lie in the pommel and in the cross plate
def blade_far(l):
    """levels 2 and 3: four sides (edge, flat, back, flat), the clipped point keeps its corner; the root is open, it lies in the cross plate"""
    s = np.array([0, .32, .60, .797, .812, .93] if l == 2 else [0, .40, .797, .93]); C, d = middle(s); n = np.c_[d[:, 2], 0 * s, -d[:, 0]]; e = PI([0, .10, .35, .62, .76, .88, .95, 1], [.0155, .0165, .0195, .0245, .0265, .0225, .0150, .0010])(s); b = np.where(s < .803, PI([0, .10, .35, .62, .797, .803], [.0150, .0150, .0175, .0215, .0250, .0250])(np.minimum(s, .803)), PI([.803, .88, .95, 1], [.0135, .0105, .0060, .0004])(np.clip(s, .803, 1))); t = np.interp(s, [0, .6, .8, 1], [.0032, .0026, .0021, .0008])
    R = np.stack([C + n * e[:, None], C + np.outer(t, [0, 1., 0]), C - n * b[:, None], C - np.outer(t, [0, 1., 0])], 1); m = len(s); V = np.vstack([R.reshape(-1, 3), tip(), R[0].mean(0)]); c = 4 * m; V, F = out(V, grid(m, 4, True) + [(c, (m - 1) * 4 + i, (m - 1) * 4 + (i + 1) % 4) for i in range(4)] + [(c + 1, (i + 1) % 4, i) for i in range(4)]); return V, F[(F != c + 1).all(1)]
def join_(P_):
    V, F, n = [], [], 0
    for v, f in P_: V.append(v); F.append(f + n); n += len(v)
    return np.vstack(V), np.vstack(F)
def grip(hi):
    if hi: z = np.linspace(-.053, .050, 120); r = .0116 + .0009 * np.abs(np.sin(z * np.pi / .0085)) ** .6 + .0008 * np.exp(-(z / .03) ** 2)
    else: z = np.array([-.054, 0, .050]); r = np.array([.0122, .0130, .0122])
    return lathe_(list(zip(z, r)), 32 if hi else 8, .92)
def hard(p, deg=42): s, F = unweld(*p, deg); return p[0][s], F
def sword(hi): return {k: hard(p) for k, p in (('blade', blade(hi)), ('shell', shell(hi)), ('hilt', hilt(hi)), ('grip', grip(hi)))}
def mesh(hi):
    o = sword(hi); V, F, C, n = [], [], [], 0
    for k, (v, f) in o.items(): V.append(v); F.append(f + n); C.append(np.tile(COL[k], (len(f), 1))); n += len(v)
    return np.vstack(V), np.vstack(F), np.vstack(C)
if __name__ == '__main__':
    import fast, sys
    q = np.load(P / 'work/tmp/fistframe.npz'); Q, FQ = q['Q'], q['F']; Hn = np.c_[-Q[:, 1], -Q[:, 0], Q[:, 2]]; FH = FQ[:, ::-1] if np.linalg.det(np.array([[0, -1, 0], [-1, 0, 0], [0, 0, 1.]])) < 0 else FQ; print({k: len(f) for k, (v, f) in sword(False).items()}, 'sum', len(mesh(False)[1]), 'tip', tip().round(3))
    for k, (v, f) in sword(True).items(): print(k, 'closest to the bare fist mm', round(1000 * float(fast.nearest(v, Hn, FH, .05)[0].min()), 1))
    rows = []
    for hi in (1, 0): V, F, C = mesh(hi); A, B, D = np.vstack([V, Hn]), np.vstack([F, FH + len(V)]), np.vstack([C, np.tile([.17, .07, .035], (len(FH), 1))]); rows += [[fast.draw(V, F, C, 0, 0, (-.09, 0, .27), .76, 675, 2), fast.draw(V, F, C, 90, 0, (0, 0, .27), .76, 675, 2), fast.draw(V, F, C, 0, 0, (0, 0, 0), .20, 675, 2), fast.draw(V, F, C, 60, 15, (0, 0, 0), .20, 675, 2)], [fast.draw(A, B, D, a, e, (0, 0, 0), .20, 675, 2) for a, e in ((90, 0), (0, 0), (180, 0), (50, 20))]]
    fast.save(rows, P / 'work/clay/sword.png')
