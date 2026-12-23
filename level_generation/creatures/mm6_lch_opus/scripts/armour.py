"""Step 1c: crown, cuirass with bats, shoulder wings, bracers, belt and buckle, boots. armour.py crown|cuirass|wing|bracer|belt|boot -> work/s_<name>.npz"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sdf import *; import skel
P = Path(__file__).resolve().parents[1]; J = skel.J; which = sys.argv[1]; out = {}; un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def save(n, F): out[n] = F.mesh() if isinstance(F, Field) else F; print(n, len(out[n][1]))
def poly(pts, u, v):
    """Signed distance to a 2D polygon, u and v broadcast."""
    p = np.asarray(pts, float); d = None; s = None
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]; e = b - a; wu, wv = u - a[0], v - a[1]; t = np.clip((wu * e[0] + wv * e[1]) / (e @ e + 1e-15), 0, 1); q = (wu - e[0] * t) ** 2 + (wv - e[1] * t) ** 2; d = q if d is None else np.minimum(d, q)
        c = ((a[1] <= v) & (b[1] > v) | (b[1] <= v) & (a[1] > v)) & (u < a[0] + (v - a[1]) * (e[0] / (e[1] if abs(e[1]) > 1e-12 else 1e-12))); s = c if s is None else s ^ c
    return np.where(s, -1, 1) * np.sqrt(d)
def sym(h): h = [tuple(x) for x in h]; return h + [(-x, z) for x, z in h[::-1] if x > 1e-9]
def grid(rows, close_u=False, cap=False):
    R, S = rows.shape[:2]; f = []
    for r in range(R - 1):
        for s in range(S if close_u else S - 1): t = (s + 1) % S; f.append((r * S + s, r * S + t, (r + 1) * S + t, (r + 1) * S + s))
    return rows.reshape(-1, 3), np.array(f)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
if which == 'crown':
    H = .0011; O, K = skel.SKULL; rx, ry, cy = .0765, .1090, .0030; TOP = .066; TH = .0042; tilt = math.radians(skel.CROWN_TILT)
    def ring(x, y): s = np.sqrt((x / rx) ** 2 + ((y - cy) / ry) ** 2); return (s - 1) * np.minimum(rx, ry) * np.clip(s, .5, 1.5) / np.maximum(np.sqrt((x / rx) ** 2 * (ry / rx) ** .8 + ((y - cy) / ry) ** 2 * (rx / ry) ** .4) / np.maximum(s, 1e-4), .3) * .92
    F = Field((-.095, -.130, .005), (.095, .125, .085), H)
    def band(x, y, z):
        lo = .037 - .0165 * np.clip(1 - np.abs(x) / .036, 0, 1) * (y < 0) + .002 * np.sin(x * 60 + 1); return np.maximum(np.abs(ring(x, y)) - TH / 2, np.maximum(lo - z, z - (TOP + .0012 * np.sin(np.arctan2(x, -y) * 5 + .6))))
    F.add(func((-.09, -.12, .01), (.09, .12, .08), band))
    a = np.linspace(0, 2 * math.pi, 121)[:-1]
    for z_, r_ in ((lambda q: TOP + .0012 * math.sin(math.atan2(q[0], -q[1]) * 5 + .6) - .0012, .0031), (lambda q: .037 - .0165 * max(0, 1 - abs(q[0]) / .036) * (q[1] < 0) + .002 * math.sin(q[0] * 60 + 1) + .001, .0030)):     # rolled edges
        c = [np.array([(rx + .0006) * math.sin(t), cy - (ry + .0006) * math.cos(t)]) for t in np.r_[a, a[:1]]]; F.add(tube([(q[0], q[1], z_(q)) for q in c], r_), k=.0015)
    for t in np.radians([26, 52, 80, 110, 142, 180, -26, -52, -80, -110, -142]): F.add(ell(((rx + .0022) * math.sin(t), cy - (ry + .0022) * math.cos(t), .0525), .0050), k=.001)
    yb = lambda x: cy - ry * np.sqrt(np.clip(1 - (x / rx) ** 2, .05, 1)); G = Field((-.055, -.135, .012), (.055, -.060, .205), H)
    st = [(.0365, .115), (.0275, .132), (.0195, .150), (.0110, .167), (.0110, .172)]; pr = [(0, .025), (.0335, .040), (.0335, .066), (.0365, .068)]
    for i, (w, z) in enumerate(st): pr += [(w, z)] + ([(st[i + 1][0], z)] if i + 1 < len(st) else [])
    pr += [(0, .190)]; PL = sym(pr); fr = [(0, .0195), (.0325, .040), (.0320, .060), (.0185, .150), (0, .150)]; FR = sym(fr)
    G.add(func((-.045, -.125, .02), (.045, -.07, .195), lambda x, y, z: np.maximum(poly(PL, x, z), np.abs(y - yb(x) + .0006 - .06 * np.maximum(z - TOP, 0) * -1 * .0) - .0026)))
    G.add(func((-.04, -.125, .012), (.04, -.07, .155), lambda x, y, z: np.maximum(poly(FR, x, z) + .0006, np.abs(y - yb(x) + .0042) - .0026)), k=.0012)
    G.cut(func((-.012, -.13, .05), (.012, -.09, .125), lambda x, y, z: np.maximum(poly([(-.0098, .058), (.0098, .058), (0, .118)], x, z), y - yb(x) + .0040)), k=.0006)
    G.add(tube([(.0092 * math.cos(t), yb(0) - .0070, .1335 + .0092 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)], .0018), k=.001).add(ell((0, yb(0) - .0062, .0385), .0045), k=.001)
    F.d = np.minimum(F.d, .05); F.noise(.0008, .013, 1).noise(.0004, .005, 2); G.noise(.0007, .014, 3).noise(.0004, .005, 4)
    for q, w in (([(.030, -.12, .100), (.012, -.12, .092), (.004, -.12, .080)], .0007), ([(-.034, -.12, .088), (-.022, -.12, .082)], .0007), ([(-.010, -.12, .165), (.003, -.12, .158)], .0006)): q = [(x, float(yb(x)) - .006, z) for x, y, z in q]; G.groove(tube(q, w, 14), .0012, .0012)
    g = Field((-.012, -.135, .118), (.012, -.090, .150), .0008).add(ell((0, yb(0) - .0068, .1335), (.0084, .0060, .0084)))
    c, s = math.cos(tilt), math.sin(tilt); Rt = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); C0 = np.array([0, 0, .05]); put = lambda m: ((m[0] - C0) @ Rt.T + C0, m[1])
    save('Crown.band', put(F.mesh())); save('Crown.plaque', put(G.mesh())); save('Gem.crown', put(g.mesh())); r = np.random.default_rng(3); TI = {}
    for i, (p, r0) in enumerate(((((.0420, -.0880, .058), (.0560, -.0950, .092), (.0655, -.0965, .130), (.0675, -.0935, .172), (.0615, -.0870, .213)), .0076), (((.0690, -.0420, .054), (.0880, -.0480, .078), (.1040, -.0500, .108), (.1110, -.0460, .143), (.1080, -.0400, .178)), .0070))):
        for k in (1, -1):
            q = np.array(p) * [k, 1, 1] + r.normal(0, .0012, 3) * np.array([[0], [.15], [.6], [1.35], [2.4]]); TI[f'Tine.{i}{"L" if k > 0 else "R"}'] = [{'p': (((q - C0) @ Rt.T + C0) * K + O).tolist(), 'w': [r0 * x * K for x in (1.2, 1.0, .76, .48, .04)]}]; T = Field(q.min(0) - .02, q.max(0) + .02, H); T.add(tube(q, [r0 * 1.2, r0 * 1.0, r0 * .76, r0 * .48, .0008], 30)); T.noise(.0006, .010, 10 + i).noise(.0004, .004, 20 + i * 2 + k); save(f'Tine.{i}{"L" if k > 0 else "R"}', put(T.mesh()))
    # the band and the plaque as few clean faces for the game mesh
    def rows(R_, cu): v, f = grid(np.array(R_), cu); return (put((v, f))[0] * K + O).tolist(), np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]).tolist()
    ths = np.radians(np.r_[0, 9, 20, 33, np.linspace(48, 312, 22), 327, 340, 351]); lo_ = lambda x, y: .037 - .0165 * max(0, 1 - abs(x) / .036) * (y < 0) + .002 * math.sin(x * 60 + 1) - .0015; hi_ = lambda t: TOP + .0012 * math.sin(math.atan2(math.sin(t), math.cos(t)) * 5 + .6) + .0015
    P_ = lambda t, e, z: [(rx + e) * math.sin(t), cy - (ry + e) * math.cos(t), z]; CB = rows([[P_(t, .0034, lo_(rx * math.sin(t), -math.cos(t))) for t in ths], [P_(t, .0034, hi_(t)) for t in ths], [P_(t, -.0022, hi_(t)) for t in ths], [P_(t, -.0022, lo_(rx * math.sin(t), -math.cos(t))) for t in ths], [P_(t, .0034, lo_(rx * math.sin(t), -math.cos(t))) for t in ths]], True)
    lv = [(.0195, .003), (.040, .0335), (.068, .0335), (.068, .0365), (.115, .0365), (.115, .0275), (.132, .0275), (.132, .0195), (.150, .0195), (.150, .0110), (.172, .0110), (.190, .0004)]; pv, pf = [], []
    for z_, w in lv:
        fr_ = -.0056 if z_ < .151 else -.0030
        for x, e in ((-w, fr_), (0, fr_ - .0014 * (z_ < .151)), (w, fr_), (w, .0024), (0, .0024), (-w, .0024)): pv.append([x, float(yb(x)) + e, z_])
    for i in range(len(lv) - 1):
        for s in range(6): a_, b_, c_, d_ = i * 6 + s, i * 6 + (s + 1) % 6, i * 6 + 6 + (s + 1) % 6, i * 6 + 6 + s; pf += [[a_, b_, c_], [a_, c_, d_]]
    import json; json.dump(dict(TI, **{'Crown.band': CB, 'Crown.plaque': ((put((np.array(pv), None))[0] * K + O).tolist(), pf)}), open(P / 'work/p_crown.json', 'w'))
    out = {n: (v * K + O, f) for n, (v, f) in out.items()}
if which in ('cuirass', 'wing', 'belt', 'cloth'):
    ZT = np.array([1.00, 1.05, 1.10, 1.17, 1.25, 1.33, 1.40, 1.455, 1.500, 1.535, 1.56]); WT = np.array([.124, .121, .1165, .1165, .132, .155, .168, .165, .149, .119, .070]); FT = np.array([.108, .104, .100, .100, .109, .121, .123, .111, .089, .062, .030]); BT = np.array([.090, .086, .086, .090, .102, .114, .118, .110, .094, .070, .035]); CY = .018
    def cs(t, v, x): return np.interp(x, t, v) if np.ndim(x) == 0 else np.interp(np.ravel(x), t, v).reshape(np.shape(x))
    zz = np.linspace(.98, 1.57, 60); sm = lambda a: spline(np.c_[ZT, a, 0 * a], 200)[:, :2]
    WI, FI, BI = (sm(a) for a in (WT, FT, BT))
    def torso(x, y, z):
        w, fr, bk = (cs(q[:, 0], q[:, 1], z) for q in (WI, FI, BI)); yy = y - CY; dy = np.where(yy < 0, fr, bk); p = 2.35; s = (np.abs(x / w) ** p + np.abs(yy / dy) ** p) ** (1 / p); return np.maximum((s - 1) * np.minimum(w, dy) * .92, z - 1.545)
    LO, HI = (-.19, -.17, 1.04), (.19, .17, 1.565); TB = Prim((-.19, -.17, .98), (.19, .17, 1.565), torso)
if which == 'cuirass':
    H = .0019; F = Field(LO, HI, H); F.add(TB)
    for k in (1, -1):
        F.add(box((k * .071, -.0985, 1.404), (.068, .0205, .050), (-7, 0, k * 17), .0195), k=.013).add(ell((k * .098, -.0740, 1.425), (.062, .034, .060), (0, 0, k * 26)), k=.016)      # chest plates: broad, flat, a step at the lower edge
        for i, (z, w, h) in enumerate(((1.290, .037, .0260), (1.236, .036, .0270), (1.180, .034, .0280))): F.add(ell((k * (w * (.99 + .03 * i)), -.0900 + .0055 * i, z + (.003 if k > 0 else -.002)), (w * 1.10, .0190, h * 1.06), (0, k * (-13 + 5 * i), k * 14)), k=.009).add(box((k * (w * .97), -.0905 + .0055 * i, z), (w * .86, .0125, h * .80), (0, k * (-12 + 5 * i), k * 13), .0120), k=.010)
        for i, z in enumerate((1.300, 1.262, 1.224)): F.add(ell((k * (.112 - .004 * i), -.052, z), (.034, .026, .0165), (0, k * -34, k * 30)), k=.012)       # ribs at the flank
        F.add(ell((k * .076, .098, 1.425), (.066, .034, .062), (0, k * 20, 0)), k=.014).add(ell((k * .110, .050, 1.372), (.050, .060, .080), (0, k * 16, 0)), k=.022).add(ell((k * .042, .086, 1.200), (.034, .032, .110)), k=.016)      # shoulder blades, the broad muscles that make the V, back strands
        F.groove(tube([(k * .010, -.135, 1.335), (k * .055, -.130, 1.322), (k * .105, -.095, 1.318), (k * .135, -.040, 1.335)], .005, 24), .0085, .011)              # under the chest
        F.groove(tube([(k * .066, -.110, 1.300), (k * .068, -.112, 1.24), (k * .058, -.110, 1.16)], .004, 20), .0032, .008)
    F.groove(tube([(0, -.135, 1.43), (0, -.128, 1.30), (0, -.115, 1.10)], .0040, 20), .0070, .009).groove(tube([(0, .140, 1.47), (0, .135, 1.33), (0, .115, 1.10)], .0060, 20), .0070, .012)
    r = np.random.default_rng(8)
    for q, R_, d in (((.095, -.115, 1.375), .020, .0050), ((-.040, -.128, 1.360), .015, .0042), ((.040, -.112, 1.200), .017, .0045), ((-.080, .118, 1.350), .022, .0050), ((.060, .112, 1.250), .018, .0045), ((-.118, -.058, 1.420), .016, .0045), ((.118, .040, 1.300), .020, .0045)): F.groove(ball(q, R_ * .12), d, R_ * 1.25)      # dents
    F.noise(.0016, .045, 1).noise(.0007, .012, 2)
    for i in range(16):                                    # cuts and scratches
        a = r.uniform(-1.3, 1.3); z = r.uniform(1.15, 1.46); w, fr = np.interp(z, WI[:, 0], WI[:, 1]), np.interp(z, FI[:, 0], FI[:, 1]); s_ = -1 if i % 4 else 1; p = np.array([w * math.sin(a), CY + s_ * (fr if s_ < 0 else fr * .9) * math.cos(a), z]); d = np.array([math.cos(a) * r.uniform(-1, 1), 0, r.uniform(-1, 1)]); d = un(d) * r.uniform(.012, .030); F.groove(tube([p - d, p, p + d], .0010, 0), .0016, .0022)
    T0 = F.d.copy(); ax = F.ax; X, Y, Z = ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]
    # neck opening: an oval, low in front
    NE = lambda t: (.076 * math.cos(t), .030 + (.114 if math.sin(t) < 0 else .056) * math.sin(t))
    ne = [NE(t) for t in np.linspace(0, 2 * math.pi, 49)[:-1]]; F.d = np.maximum(F.d, -np.maximum(poly(ne, X, Y), 1.40 - Z))
    for k in (1, -1): F.cut(ell((k * .185, .018, 1.440), (.062, .062, .088)), k=.003)                                                      # arm holes
    from scipy.ndimage import map_coordinates as mc_
    def at(D, p): p = np.asarray(p, float); return mc_(D, ((p - F.lo) / H).reshape(-1, 3).T, order=1, mode='nearest').reshape(p.shape[:-1])
    hem = []
    for a_ in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        q_ = np.linspace(.2, .999, 400); p_ = np.c_[.185 - .062 * np.sqrt(1 - q_ ** 2), .018 + .062 * q_ * math.cos(a_), 1.440 + .088 * q_ * math.sin(a_)]; e_ = at(T0, p_); hem.append(p_[np.argmax(e_ > 0) if (e_ > 0).any() else -1])
    hem = np.array(hem); j_ = np.arange(48)
    for _ in range(4): hem = (hem[j_ - 1] + 2 * hem + hem[(j_ + 1) % 48]) / 4
    th_ = np.linspace(-math.pi, math.pi, 361); up_ = np.r_[np.linspace(1.04, 1.38, 100), np.linspace(0, math.radians(80), 61)[1:]]; SF = np.zeros((len(up_), 361, 3)); r_ = np.linspace(.03, .24, 421)
    for i_, u_ in enumerate(up_):
        e_ = 0. if i_ < 100 else u_; z_ = u_ if i_ < 100 else 1.38; d_ = np.stack([np.sin(th_) * math.cos(e_), -np.cos(th_) * math.cos(e_), 0 * th_ + math.sin(e_)], -1); p_ = np.array([0, CY, z_]) + d_[:, None] * r_[None, :, None]; q_ = at(T0, p_); k_ = np.argmax(q_ > 0, 1); k_ = np.where(k_ == 0, 1, k_); x0, x1 = q_[np.arange(361), k_ - 1], q_[np.arange(361), k_]; SF[i_] = np.array([0, CY, z_]) + d_ * (r_[k_ - 1] + (r_[1] - r_[0]) * np.clip(-x0 / (x1 - x0 + 1e-9), 0, 1))[:, None]
    SOL = F.d.copy(); F.d = np.maximum(SOL, -(T0 + .0050))
    gash = [(-.098, 1.262), (-.083, 1.248), (-.079, 1.232), (-.067, 1.214), (-.071, 1.199), (-.058, 1.176), (-.072, 1.185), (-.082, 1.206), (-.094, 1.216), (-.091, 1.236), (-.104, 1.246)]
    F.d = np.maximum(F.d, -np.where(Y < 0, poly(gash, X, Z), 1)); F.d = np.maximum(F.d, 1.060 - Z); save('Cuirass', F); np.savez(P / 'work/p_cuirass.npz', S=SF, th=th_, up=up_, hem=hem, gash=np.array(gash), CY=CY)
    HM = Field((.08, -.10, 1.32), (.22, .13, 1.57), .0014); HM.add(tube(np.vstack([hem, hem[:2]]), .0068, 130)).noise(.0007, .012, 55); save('Hem.L', HM)
    E = Field(LO, HI, .0016); T1 = Field(LO, HI, .0016)       # bats lie on the finished surface
    from scipy.ndimage import map_coordinates
    t = map_coordinates(T0, np.meshgrid(*[(a - F.lo[i]) / H for i, a in enumerate(E.ax)], indexing='ij'), order=1, mode='nearest'); X, Y, Z = E.ax[0][:, None, None], E.ax[1][None, :, None], E.ax[2][None, None, :]
    fb = sym([(0, 1.4640), (.012, 1.4760), (.022, 1.4600), (.046, 1.4660), (.078, 1.4840), (.114, 1.4880), (.098, 1.4640), (.084, 1.4500), (.071, 1.4240), (.061, 1.4400), (.047, 1.4420), (.039, 1.4090), (.031, 1.4240), (.021, 1.3980), (.009, 1.3420), (0, 1.2790)]); bb = sym([(0, 1.4700), (.008, 1.4720), (.013, 1.4860), (.019, 1.4680), (.050, 1.4780), (.092, 1.4900), (.134, 1.4880), (.119, 1.4640), (.104, 1.4300), (.092, 1.4460), (.077, 1.4440), (.064, 1.4040), (.052, 1.4220), (.037, 1.4200), (.026, 1.3860), (.014, 1.3940), (0, 1.3460)])
    for n, pl, sd in (('Bat.front', fb, -1), ('Bat.back', bb, 1)):
        q = poly(pl, X, Z); bev = np.clip(.0040 + q * .35, -.001, .0); E.d = np.maximum(np.maximum(q, t - .0044 - bev * 0), np.maximum(-(t + .002), -sd * (Y - CY))).astype(F4); E.noise(.0005, .010, 31); save(n, E)
    tz = lambda x, y: next((z for z in np.arange(1.56, 1.40, -.001) if map_coordinates(T0, [[(x - F.lo[0]) / H], [(y - F.lo[1]) / H], [(z - F.lo[2]) / H]], order=1)[0] < 0), 1.44)
    rim = np.array([(*NE(t_), tz(*NE(t_)) + .001) for t_ in np.linspace(0, 2 * math.pi, 41)[:-1]]); k_ = np.arange(40)
    for _ in range(3): rim[:, 2] = (rim[k_ - 1, 2] + rim[:, 2] * 2 + rim[(k_ + 1) % 40, 2]) / 4
    print('rim z', rim[:, 2].min().round(3), rim[:, 2].max().round(3)); np.save(P / 'work/neck_rim.npy', rim); G = Field((-.11, -.09, 1.39), (.11, .12, 1.57), .0014); G.add(tube(np.vstack([rim, rim[:2]]), .0088, 120)).noise(.0007, .012, 5); save('Rim', G)
    y0 = min(y for y in np.arange(-.16, 0, .001) if map_coordinates(T0, [[(0 - F.lo[0]) / H], [(y - F.lo[1]) / H], [(1.432 - F.lo[2]) / H]], order=1)[0] < 0); g = Field((-.022, y0 - .035, 1.41), (.022, y0 + .02, 1.456), .0010); g.add(ell((0, y0 - .012, 1.432), (.0130, .0085, .0130))); save('Gem.chest', g); G = Field((-.03, y0 - .035, 1.40), (.03, y0 + .02, 1.464), .0010); G.add(tube([(.0142 * math.cos(a), y0 - .0100, 1.432 + .0150 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 30)], .0026)); save('Rim.chest', G)
    I = Field((-.17, -.15, 1.0), (.17, .15, 1.54), .004); I.add(Prim((-.17, -.15, 1.0), (.17, .15, 1.53), lambda x, y, z: torso(x, y, z) + .021)).cut(ell((0, .000, 1.50), (.075, .070, .085)), k=.02); I.d = np.maximum(I.d, 1.03 - I.ax[2][None, None, :])      # dried body inside: dark, seen through holes
    for i, z in enumerate((1.262, 1.226, 1.190)):
        q = []
        for a in np.linspace(-1.5, -.15, 9):
            zq = z - .02 * (a + .75); rr = next(r_ for r_ in np.arange(.05, .2, .001) if torso(np.array([r_ * math.sin(a)]), np.array([CY - r_ * math.cos(a)]), np.array([zq]))[0] > -.0165); q.append((rr * math.sin(a), CY - rr * math.cos(a), zq))
        I.add(tube(q, .0080, 24), k=.004)
    save('Inner', I.noise(.0015, .02, 9))
    N_ = Field((.075, -.075, 1.315), (.175, .110, 1.560), .0018); N_.add(Prim((-.19, -.17, .98), (.19, .17, 1.565), lambda x, y, z: torso(x, y, z) + .020))      # what an empty arm hole shows: ribs over a dried chest
    for z in (1.350, 1.386, 1.422, 1.458, 1.494):
        q = []
        for a in np.linspace(.75, 2.40, 11):
            zq = z + .030 * (a - 1.57); rr = next(r_ for r_ in np.arange(.04, .22, .001) if torso(np.array([r_ * math.sin(a)]), np.array([CY - r_ * math.cos(a)]), np.array([zq]))[0] > -.0185); q.append((rr * math.sin(a), CY - rr * math.cos(a), zq))
        N_.add(tube(q, .0088, 30), k=.003)
    N_.noise(.0012, .012, 77).noise(.0005, .005, 78); save('Niche.L', N_)
if which == 'belt':
    H = .0018; F = Field((-.19, -.18, .95), (.19, .17, 1.15), H); Z0, Z1 = .985, 1.116
    def belt(x, y, z): t = torso(x, y, np.full_like(z, 1.07)) - .0125; e = .003 * np.sin(np.arctan2(x, -y) * 3 + 1) ; return np.maximum(np.abs(t) - .0055, np.maximum(Z0 + e - z, z - Z1 - e))
    F.add(Prim((-.16, -.15, .97), (.16, .14, 1.13), belt)); a = np.linspace(0, 2 * math.pi, 181)
    def on(t, off):                                        # point on the belt's outside at angle t
        for r_ in np.arange(.08, .17, .0005):
            if torso(np.array([r_ * math.sin(t)]), np.array([CY - r_ * math.cos(t)]), np.array([1.07]))[0] > off: return r_ * math.sin(t), CY - r_ * math.cos(t)
    ring = [on(t, .0170) for t in a[::4]]; e = lambda t: .003 * math.sin(t * 3 + 1)
    for z, s_ in ((Z0 + .006, 1), (Z1 - .006, -1)): F.add(tube([(q[0], q[1], z + s_ * e(t)) for q, t in zip(ring, a[::4])], .0052), k=.003)
    F.noise(.0011, .020, 1).noise(.0006, .007, 2); save('Belt', F)
    yf = on(0, .0180)[1]; zc = 1.048; R0 = .062; C = np.array([0, yf - .004, zc]); T = Field((-.08, yf - .035, zc - .08), (.08, yf + .03, zc + .08), .0013); bow = lambda x: (x / .13) ** 2 * .018
    T.add(func((-.075, yf - .03, zc - .075), (.075, yf + .02, zc + .075), lambda x, y, z: np.maximum(np.sqrt(x ** 2 + (z - zc) ** 2) - R0 + .004, np.abs(y - C[1] - bow(x)) - .005))); dr = [(-.042, .010), (-.036, .021), (-.020, .029), (-.008, .028), (.003, .038), (.011, .030), (.026, .032), (.030, .021), (.043, .016), (.039, .003), (.047, -.009), (.037, -.015), (.037, -.030), (.025, -.029), (.014, -.042), (.008, -.030), (-.010, -.036), (-.003, -.022), (-.018, -.021), (-.036, -.013), (-.031, -.005), (-.014, -.009), (-.004, -.001), (-.014, .006), (-.028, .002), (-.036, .001)]
    [T.add(tube([(r_ * math.cos(t), C[1] - .0050 + bow(r_ * math.cos(t)), zc + r_ * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)], .0014), k=.001) for r_ in (.0475,)]; T.noise(.0005, .009, 5); save('Disc', T)
    G = Field((-.085, yf - .035, zc - .085), (.085, yf + .03, zc + .085), .0014); G.add(tube([(R0 * math.cos(t), C[1] - .003 + bow(R0 * math.cos(t)), zc + R0 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)], .0068))
    for t in np.linspace(0, 2 * math.pi, 13)[:-1]: G.add(ell((R0 * math.cos(t), C[1] - .0085 + bow(R0 * math.cos(t)), zc + R0 * math.sin(t)), .0030), k=.001)
    save('Buckle', G.noise(.0005, .010, 6))
    B = Field((-.14, -.10, .85), (.14, .13, 1.07), .002)     # pelvis, mostly hidden: sacrum, sit bones, hip sockets
    B.add(ell((0, .070, 1.01), (.040, .024, .055)));
    for k in (1, -1):
        B.add(ell((k * .080, .035, 1.020), (.050, .020, .050), (0, 0, k * 40)), k=.02).add(ell((k * .086, .018, .978), (.030, .034, .034)), k=.015).add(tube([(k * .070, .010, .965), (k * .040, -.045, .950), (k * .006, -.058, .940)], [.015, .011, .013], 16), k=.012).add(tube([(k * .075, .030, .960), (k * .062, .035, .915), (k * .045, .010, .890), (k * .020, -.040, .925)], [.017, .015, .012, .010], 20), k=.012).cut(ball((k * .104, .012, .972), .0320), k=.004)
    save('Bone.pelvis', B.noise(.0012, .02, 7))
if which == 'wing':
    # his left shoulder wing: u over the shoulder from front to back, v from the chest plate to the flared rim
    U = np.radians(np.linspace(-118, 118, 73)); V_ = np.linspace(0, 1, 25); rows = []; rng = np.random.default_rng(4)
    def edge(u):
        c, s = math.cos(u), math.sin(u); sq = lambda x, p: math.copysign(abs(x) ** p, x); up_ = max(c, 0); t = float(ss(.02, .62, c)); pk = max(0, 1 - abs(u) / .62) ** 1.4      # square shoulder, point in the middle
        a = np.array([.126 + .016 * (1 - c), .018 + .078 * sq(s, .85), 1.434 + (.092 if c > 0 else .070) * sq(c, .8)]); b = np.array([.170 + .088 * t + .022 * pk + .010 * max(-c, 0), .018 + .108 * sq(s, .62), 1.432 + (.104 if c > 0 else .090) * sq(c, .62) + .026 * pk]); m = a * .5 + b * .5 + np.array([-.004 * t, 0, -.004 * t]) + np.array([0, .010 * s, 0]); return a, m, b
    for u in U:
        a, m, b = edge(u); rows.append([(1 - v) ** 2 * a + 2 * v * (1 - v) * m + v * v * b for v in V_])
    R = np.array(rows); n = np.cross(np.gradient(R, axis=0), np.gradient(R, axis=1)); n /= np.linalg.norm(n, axis=2)[..., None]; n *= np.sign((n * (R - [.15, .018, 1.40])).sum(2).mean())
    F = Field(R.reshape(-1, 3).min(0) - .03, R.reshape(-1, 3).max(0) + .03, .0017); from scipy.spatial import cKDTree
    fine = []; 
    for i in range(len(U) - 1):
        for t in (0, .5): fine.append(R[i] * (1 - t) + R[i + 1] * t)
    fine = np.array(fine + [R[-1]]); f2 = np.zeros((fine.shape[0], fine.shape[1] * 2 - 1, 3)); f2[:, ::2] = fine; f2[:, 1::2] = (fine[:, 1:] + fine[:, :-1]) / 2; T = cKDTree(f2.reshape(-1, 3)); G = np.stack(np.meshgrid(*F.ax, indexing='ij'), -1).reshape(-1, 3); d, _ = T.query(G, distance_upper_bound=.03); F.d = np.minimum(d - .0038, .05).reshape(F.n).astype(F4)
    F.add(tube(R[:, -1], .0072, 90), k=.004).add(tube(R[:, 0] + [.004, 0, .001], .0060, 90), k=.004).add(tube([R[0, 0], R[0, 12], R[0, -1]], .0058, 16), tube([R[-1, 0], R[-1, 12], R[-1, -1]], .0058, 16), k=.004)
    for i in range(6, 72, 10): F.add(ell(R[i, 21] + n[i, 21] * .004, .0050), k=.0012)
    F.noise(.0011, .017, 1).noise(.0006, .006, 2); save('Wing.L', F)
    ui = [0, 9, 18, 24, 29, 33, 36, 39, 43, 48, 54, 63, 72]; vi = [0, 12, 24]; th = [.0048, .0042, .0068]; nR = np.stack([R[:, j] + s_ * n[:, j] * th[i] for s_ in (1, -1) for i, j in enumerate(vi)], 1)[ui]; m_ = len(ui); W_, wf = nR.reshape(-1, 3), []      # six points a section: outside in, then back on the inside
    for i in range(m_ - 1):
        for a_, b_ in ((0, 1), (1, 2), (2, 5), (5, 4), (4, 3), (3, 0)): p0, p1, q0, q1 = i * 6 + a_, i * 6 + b_, (i + 1) * 6 + a_, (i + 1) * 6 + b_; wf += [(p0, p1, q1), (p0, q1, q0)]
    for i, g_ in ((0, 1), (m_ - 1, -1)):
        for t_ in ((0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)): t_ = [i * 6 + x for x in t_]; wf.append(tuple(t_ if g_ > 0 else t_[::-1]))
    import json; json.dump({'Wing.L': [W_.tolist(), [list(x) for x in wf]]}, open(P / 'work/p_wing.json', 'w'))
if which == 'bracer':
    e, w = J['elbow'], J['wrist']; L = np.linalg.norm(w - e); z = un(w - e); y = -un(np.array([0, -1, 0]) - z * (z @ [0, -1, 0])); x = np.cross(y, z); M_ = np.c_[x, y, z]; H = .0016; f = lambda p: e + M_ @ np.asarray(p, float); outer = -1 if x[0] < 0 else 1       # x points outwards
    rad = lambda t: np.interp(t, [.05, .09, .14, .20, L - .012, L + .01], [.0520, .0480, .0435, .0400, .0360, .0365])
    lo, hi = np.minimum(e, w) - .08, np.maximum(e, w) + .08; F = Field(lo, hi, H); T0_, T1_ = .072, L - .010
    def loc(X, Y, Z): q = [X - e[0], Y - e[1], Z - e[2]]; return [sum(M_[j, i] * q[j] for j in range(3)) for i in range(3)]
    def br(X, Y, Z):
        a, b, t = loc(X, Y, Z); r = np.sqrt((a - .001) ** 2 + (b * 1.02) ** 2); top = T0_ - .034 * outer * a / .045 - .006 * b / .045; return np.maximum(np.abs(r - np.interp(np.ravel(t), np.linspace(0, L + .02, 40), rad(np.linspace(0, L + .02, 40))).reshape(t.shape)) - .0024, np.maximum(top - t, t - T1_))
    F.add(Prim(lo, hi, br)); a = np.linspace(0, 2 * math.pi, 41)
    top = [f((.001 + rad(T0_ - .034 * outer * math.cos(t)) * math.cos(t), rad(T0_) * math.sin(t), T0_ - .034 * outer * math.cos(t) - .006 * math.sin(t) + .002)) for t in a]; bot = [f((.001 + rad(T1_) * math.cos(t), rad(T1_) * math.sin(t), T1_ - .003)) for t in a]; F.add(tube(top, .0062, 80), k=.002).add(tube(bot, .0054, 80), k=.002)
    tg = .105; c0 = np.array([.001 + outer * (rad(tg) + .001), 0, tg])
    for t, d, r_ in ((.150, .0014, .013), (.170, .0015, .011), (.205, .0014, .012)): F.groove(ball(f((outer * .038 * math.cos(t * 40), .038 * math.sin(t * 40), t)), .004), d, r_)
    F.noise(.0010, .020, 1).noise(.0006, .007, 2); save('Bracer.L', F)
    G = Field(f(c0) - .035, f(c0) + .035, .0011); al = un(np.array([(rad(tg + .01) - rad(tg - .01)) * outer, 0, .02])); ot = np.array([al[2] * outer, 0, -al[0] * outer]); G.add(tube([f(c0 + al * .0205 * math.sin(t) + np.array([0, 1, 0]) * .0118 * math.cos(t) + ot * .0012) for t in a], .0027)); save('Rim.bracer.L', G)
    g = Field(f(c0) - .032, f(c0) + .032, .0010); g.add(ell(f(c0 + ot * .0010), (.0110, .0078, .0195), M_ @ np.c_[[0, 1, 0], ot, al])); save('Red.bracer.L', g)
if which == 'boot':
    an, kn = J['ankle'], J['knee']; H = .0018; F = Field((.04, -.250, -.004), (.245, .115, .40), H); cx = .134; bend = lambda y: .13 * np.clip(-.01 - y, 0, 1)      # the foot turns a little outwards
    SH = [(cx + .002, .030, .368, .0560), (cx + .001, .031, .310, .0535), (cx, .031, .240, .0505), (cx, .030, .170, .0455), (cx, .028, .110, .0420), (cx, .026, .070, .0415)]
    F.add(tube([s[:3] for s in SH], [s[3] for s in SH], 24, ((1, 0, 0), .94)))
    F.add(ell((cx, .036, .052), (.0405, .044, .054)), k=.02).add(tube([(cx + bend(y), y, z) for y, z in ((.010, .090), (-.040, .072), (-.095, .052), (-.150, .044), (-.182, .040))], [.0395, .0385, .0385, .0390, .0320], 24, ((0, 0, 1), .94)), k=.022)
    F.add(ell((cx + bend(-.105), -.105, .040), (.0465, .064, .032)), k=.018).add(tube([(cx, .030, .034), (cx + bend(-.08), -.080, .034)], [.034, .037]), k=.016)
    F.add(ell((cx + bend(-.165), -.163, .040), (.0510, .0500, .0365)), k=.005).groove(tube([(cx + bend(-.128) + .054 * math.sin(t), -.124 + .010 * math.cos(t), .036 + .050 * math.cos(t)) for t in np.linspace(-1.75, 1.75, 24)], .0012), .0035, .0040)      # toe cap with its seam
    F.d = np.maximum(F.d, .014 - F.ax[2][None, None, :])
    r = np.random.default_rng(2)
    for z, dp, tl in ((.082, .0060, .3), (.104, .0065, .2), (.127, .0058, -.15), (.150, .0050, .22), (.176, .0042, -.2), (.205, .0034, .18), (.262, .0024, -.2)):         # creases round the ankle
        ph = r.uniform(0, 6); pts = [(cx + .046 * math.sin(t), .028 - .047 * math.cos(t), z + tl * .03 * math.cos(t) + .006 * math.sin(2 * t + ph)) for t in np.linspace(-2.6, 2.6, 22)]; F.groove(tube(pts, .0025), dp, .010)
    for y_, d in ((-.056, .0045), (-.078, .0040), (-.100, .0036)): F.groove(tube([(cx + bend(y_) - .047, y_ + .01, .045), (cx + bend(y_) - .02, y_, .088), (cx + bend(y_) + .02, y_ - .002, .088), (cx + bend(y_) + .050, y_ + .012, .045)], .002, 14), d, .007)
    F.groove(tube([(cx - .041, .052, .03), (cx - .036, .038, .070), (cx - .010, .068, .092), (cx + .020, .068, .092), (cx + .040, .038, .070), (cx + .046, .052, .03)], .0012, 30), .0020, .0025)
    F.groove(box((cx, -.022, .235), (.0055, .03, .075), None, .002), .0040, .004); F.noise(.0016, .022, 1).noise(.0007, .007, 2)
    S0 = F.d.copy(); inn = tube([s[:3] for s in SH[:3]] + [(cx, .031, .29)], [s[3] - .0055 for s in SH[:3]] + [.045], 0, ((1, 0, 0), .94)); F.cut(tube([(cx + .002, .030, .42), (cx + .001, .031, .300)], [.0505, .0465], 0, ((1, 0, 0), .94)), k=.003); save('Boot.L', F)
    G = Field((.05, -.25, -.004), (.245, .11, .06), .0016); out2 = [(.0, .092), (.026, .084), (.043, .060), (.0465, .030), (.043, -.004), (.043, -.034), (.050, -.075), (.0565, -.118), (.0545, -.158), (.043, -.194), (.022, -.217), (0, -.223)]; so = [(cx + x + bend(y), y) for x, y in out2] + [(cx - x * .96 + bend(y), y) for x, y in out2[::-1] if x > 0]
    X, Y, Z = G.ax[0][:, None, None], G.ax[1][None, :, None], G.ax[2][None, None, :]; q = poly(so, X, Y); top_ = .0225 + .004 * np.clip(-(Y + .12) / .1, 0, 1); G.d = np.maximum(q, np.maximum(-Z, Z - top_)).astype(F4); G.d = np.maximum(G.d, -np.maximum(np.maximum(Y - .006, -Y - .055), Z - .0085)).astype(F4); G.groove(func((0, -1, 0), (1, 1, .03), lambda x, y, z: np.maximum(np.abs(z - .0150) - .0006, -q - .004)), .0016, .0014).noise(.0008, .014, 4); save('Sole.L', G)      # welt with a stitched groove, separate heel
    st = np.array(so); ns = len(st); zt = .0225 + .004 * np.clip(-(st[:, 1] + .12) / .1, 0, 1); mid_ = np.array([cx + .004, -.05]); inn_ = st + (np.c_[cx + bend(st[:, 1]), np.clip(st[:, 1], -.17, .05)] - st) * .50; SV = np.concatenate([np.c_[st, 0 * zt], np.c_[st, zt], np.c_[inn_, zt + .003], [[cx + .004, -.02, 0]]]); sf_ = []
    for j in range(ns): k = (j + 1) % ns; sf_ += [(j, k, ns + k), (j, ns + k, ns + j), (ns + j, ns + k, 2 * ns + k), (ns + j, 2 * ns + k, 2 * ns + j), (k, j, 3 * ns)]
    sf_ = np.array(sf_); nn_ = np.cross(SV[sf_[:, 1]] - SV[sf_[:, 0]], SV[sf_[:, 2]] - SV[sf_[:, 0]])[0]; sf_ = sf_ if nn_ @ (SV[sf_[0]].mean(0) - [cx, -.05, 0]) > 0 else sf_[:, ::-1]; SOLE = [SV.tolist(), sf_.tolist()]
    # turned-down ragged cuff
    C = Field((.04, -.075, .24), (.235, .135, .40), .0016); rg = np.random.default_rng(6); an_ = np.linspace(0, 2 * math.pi, 15)[:-1]; low = np.array([.314 if i % 2 else .266 for i in range(14)]) + rg.uniform(-.012, .012, 14); low[[6, 7, 8]] = [.312, .240, .306]
    X, Y, Z = C.ax[0][:, None, None], C.ax[1][None, :, None], C.ax[2][None, None, :]; th = np.arctan2(X - cx, Y - .031); lz = np.interp(np.ravel(th) % (2 * math.pi), np.r_[an_, 2 * math.pi], np.r_[low, low[0]]).reshape(th.shape); rr = np.sqrt(((X - cx - .0015) / .94) ** 2 + (Y - .0305) ** 2); wav = .0022 * np.sin(th * 5 + 1)
    tgt = np.interp(C.ax[2], [.24, .30, .345, .372], [.0760, .0725, .0660, .0585])[None, None, :] + wav; C.d = np.maximum(np.abs(rr - tgt) - .0030, np.maximum(lz - Z, Z - .372 - .004 * np.sin(th * 3))).astype(F4); C.add(tube([(cx + .0015 + .0560 * .94 * math.sin(t), .0305 + .0560 * math.cos(t), .370 + .004 * math.sin(t * 3)) for t in np.linspace(0, 2 * math.pi, 50)], .0055), k=.004); C.noise(.0012, .016, 7).noise(.0005, .006, 8); save('Cuff.L', C)
    rings = [(.0490, lambda i: .362), (.0605, lambda i: .3755), (.0690, lambda i: .340), (.0775 - 0, lambda i: low[i]), (.0705, lambda i: low[i] + .003), (.0440, lambda i: .334)]; cv = np.array([(cx + .0015 + r * .94 * math.sin(a), .0305 + r * math.cos(a), z(i)) for r, z in rings for i, a in enumerate(an_)]); cf_ = np.array([q for r in range(5) for j in range(14) for q in ((r * 14 + j, (r + 1) * 14 + j, (r + 1) * 14 + (j + 1) % 14), (r * 14 + j, (r + 1) * 14 + (j + 1) % 14, r * 14 + (j + 1) % 14))])
    nn_ = np.cross(cv[cf_[:, 1]] - cv[cf_[:, 0]], cv[cf_[:, 2]] - cv[cf_[:, 0]]); mm_ = cf_[:, 0] // 14 == 2; cf_ = cf_ if (nn_ * (cv[cf_].mean(1) - [cx, .0305, .33]) * [1, 1, 0])[mm_].sum() > 0 else cf_[:, ::-1]
    import json; json.dump({'Sole.L': SOLE, 'Cuff.L': [cv.tolist(), cf_.tolist()]}, open(P / 'work/p_boot.json', 'w'))      # the game's cuff keeps every torn point
    R_ = Field((.04, -.075, .24), (.235, .135, .40), .0012); 
    for t in np.radians([150, 210, 60, 300]): R_.add(ell((cx + .0015 + .0735 * .94 * math.sin(t), .0305 + .0735 * math.cos(t), .318), .0066))
    save('Red.boot.L', R_); g = Field((.17, -.01, .32), (.225, .075, .375), .0010); g.add(ell((cx + .0015 + .0680 * .94, .0305, .346), (.0055, .0105, .0105))); save('Gem.boot.L', g)
    B = Field((.10, -.06, .13), (.17, .01, .33), .0011)
    for z in (.175, .210, .245):
        for k in (1, -1): y0 = -.0165 + (z - .21) * -.02; B.add(tube([(cx - k * .016, y0 + .004, z - .013), (cx, y0 - .0052 - .002 * k, z), (cx + k * .016, y0 + .004, z + .013)], .0026, 12), k=.001)
    save('Lace.L', B.noise(.0004, .005, 3))
np.savez_compressed(P / f'work/s_{which}.npz', names=np.array(list(out)), **{n + '_v': v for n, (v, f_) in out.items()}, **{n + '_f': f_ for n, (v, f_) in out.items()})
