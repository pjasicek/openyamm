"""Spear and buckler, each in its own node's axes. Spear: z to the point, y up, grip at 0. Buckler: z away from the arm, y to the elbow. build(hi) -> Mesh parts. PARTS: what grip.py closes the fist on."""
from geo import *
WOOD, GRN, STEEL, HIDE, EDGE, INS, STRAP, FTH = (.36, .22, .11), (.20, .36, .09), (.56, .58, .60), (.55, .43, .24), (.22, .34, .11), (.07, .07, .06), (.74, .54, .13), (.22, .19, .16)
RG, FRONT, BACK_ = .0130, .935, .85
def spear(hi=False):
    m = Mesh(); z = np.linspace(-BACK_, FRONT - .235, 60 if hi else 6); S = 20 if hi else 6; r = np.interp(z, [-BACK_, -BACK_ + .02, 0, .5, .7], [.0095, .0120, RG, .0118, .0105]) * (1 + (.05 * np.sin(23 * z) if hi else 0)); c = np.c_[.004 * np.sin(5 * z), .005 * np.sin(3.1 * z + .4) - .005 * math.sin(.4), z]; v, f = tube(c, r, S, up=(0, 1, 0)); m.add('Shaft', v, f, WOOD)
    for n, (a, b, R) in enumerate(((.078, .165, .0186), (.195, .245, .0178), (.425, .470, .0175), (.655, .715, .0180))):
        k = 60 if hi else 4; zz = np.linspace(a, b, k); u = np.linspace(0, 1, k); rr = R * (.80 + .20 * np.sin(np.pi * np.clip(u, .0, 1)) ** .4) + (.0011 * np.sin((b - a) * 1000 * 1.2 * u) if hi else 0); o = np.c_[.004 * np.sin(5 * zz), .005 * np.sin(3.1 * zz + .4) - .005 * math.sin(.4), zz]; v, f = tube(o, rr, 24 if hi else 7, up=(0, 1, 0)); m.add(f'Winding{n}', v, f, GRN)
    P_ = np.array([(.0, .0055, .0050), (.05, .0075, .0055), (.075, .0190, .0065), (.12, .0205, .0060), (.19, .0120, .0045)]); z0, zt = FRONT - .245, FRONT
    if hi: x = np.linspace(0, .19, 40); P_ = np.c_[x, np.interp(x, P_[:, 0], P_[:, 1]) * (1 + .05 * np.sin(x * 260)), np.interp(x, P_[:, 0], P_[:, 2]) * (1 + .10 * np.sin(x * 190))]
    A = np.linspace(0, 2 * np.pi, 24 if hi else 4, endpoint=False); w = lambda a: np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (1.4 if hi else 1); h = lambda a: np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (1.4 if hi else 1); rows = np.array([[[q * h(a), p * w(a), z0 + x] for a in A] for x, p, q in P_]); c0 = np.array([.004 * math.sin(5 * z0), .005 * math.sin(3.1 * z0 + .4) - .005 * math.sin(.4), 0]); rows += c0; v, f = grid(rows, cap0=True); t = len(v); v = np.vstack([v, c0 + [0, 0, zt]]); k = (len(P_) - 1) * len(A); f += [[k + i, k + (i + 1) % len(A), t] for i in range(len(A))]; m.add('Point', v, outward(v, f), STEEL); return m
def tassels(hi=False):
    """two cords with a feather each, hung at z .125 and .300; in the spear's axes, down is -y. Returns part, chain name, share along the chain per vertex"""
    o = []
    for n, z, l, fl, w in (('A', .125, .070, .150, .0155), ('B', .300, .115, .120, .0135)):
        for k in ('cord', 'feather'):
            if k == 'cord': c = np.array([[0, .002, z], [.001, -l * .5, z], [0, -l - .01, z]]); v, f = tube(spline(c, 24 if hi else 3), .0030, 8 if hi else 3, up=(1, 0, 0)); col = (.16, .10, .07)
            else:
                x = np.linspace(0, 1, 26 if hi else 4)[:None if hi else -1]; pr = w * np.sin(np.pi * np.clip(.12 + .86 * x ** .8, 0, 1)) ** .8; S = 16 if hi else 4; A = np.linspace(0, 2 * np.pi, S, endpoint=False); rows = np.array([[[p * np.cos(a) * (1 + (.10 * math.sin(40 * q + 3 * np.cos(a)) if hi else 0)) * .30, -l - fl * q, z + p * np.sin(a)] for a in A] for q, p in zip(x, pr)]); v, f = grid(rows, cap0=True); t = len(v); v = np.vstack([v, [0, -l - fl, z]]); q = (len(x) - 1) * S; f += [[q + i, q + (i + 1) % S, t] for i in range(S)]; f = outward(v, f); col = FTH
            o.append((f'Tassel{n}.{k}', n, np.asarray(v), f, col))
    return o
OCT = np.array([(.105, .300), (.232, .150), (.232, -.150), (.105, -.300), (-.105, -.300), (-.232, -.150), (-.232, .150), (-.105, .300)]) * [.80, .765]
def dish(p): r = np.linalg.norm(p / [.186, .230], axis=-1); return .034 - .072 * r ** 1.8                      # a clear dome, 7 cm deep
edge_ = lambda x, y: float(dish(np.array([x, y]))) - .0065
def buckler(hi=False, arm=None):
    """arm: (n,3) forearm points and radii in these axes for the straps"""
    m = Mesh(); K = 48 if hi else 8; a = np.linspace(0, 8, K, endpoint=False); O = np.array([OCT[int(x)] * (1 - x % 1) + OCT[(int(x) + 1) % 8] * (x % 1) for x in a]); L = np.linspace(0, 1, 26)[1:] if hi else np.array([.40, .74, 1.]); bump = lambda q: (.0022 * np.sin(61 * q[..., 0] + 17 * q[..., 1]) * np.sin(47 * q[..., 1] - 9 * q[..., 0]) + .0014 * np.sin(140 * q[..., 0]) * np.sin(131 * q[..., 1])) if hi else 0
    def face(dz, sg, col, name):
        rows = np.array([O * l for l in L]); z = dish(rows) + dz + (bump(rows) if sg > 0 else 0); g = np.concatenate([rows, z[..., None]], 2); v, f = grid(g); v = np.vstack([v, [0, 0, dish(np.zeros(2)) + dz]]); c = len(v) - 1; f += [[c, (i + 1) % K, i] for i in range(K)]; t = tri(f); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])[:, 2].sum(); m.add(name, v, f if n * sg > 0 else [q[::-1] for q in f], col); return g[-1]
    A = face(.006, 1, HIDE, 'Face'); B = face(-.006, -1, INS, 'Inside'); n = un(np.c_[O, 0 * O[:, 0]]); prof = [(-.012, .010), (.006, .009), (.007, -.007), (-.012, -.009)]
    if hi: t = np.linspace(0, 2 * np.pi, 16, endpoint=False); prof = [(-.003 + .0100 * np.cos(q), .0105 * np.sin(q)) for q in t]
    M_ = (A + B) / 2; rows = np.array([[M_[i] + n[i] * p[0] * (1 + (.10 * math.sin(i * 2.6) if hi else 0)) + [0, 0, p[1]] for p in prof] for i in range(K)]); v, f = grid(rows, close_v=True); m.add('Rim', v, outward(v, f), EDGE)
    if arm is not None:
        for j, (y, tl) in enumerate(((.066, .38), (-.062, .34))):
            q = arm[np.abs(arm[:, 1] - y) < .030]; c = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 2].min() + q[:, 2].max()) / 2]); a_ = np.arctan2(q[:, 2] - c[1], q[:, 0] - c[0]); r_ = np.hypot(q[:, 0] - c[0], q[:, 2] - c[1]); n_ = 40 if hi else 9; T_ = np.linspace(math.pi * .97, 2.03 * math.pi, n_); hw = .0185      # under the arm, from the shield round to the shield
            ext = np.array([r_[np.abs((a_ - t + math.pi) % (2 * math.pi) - math.pi) < .30].max() for t in np.linspace(math.pi * .97, 2.03 * math.pi, 40)]); ext = np.convolve(np.r_[[ext[0]] * 4, ext, [ext[-1]] * 4], np.ones(9) / 9, 'valid'); r = (np.interp(T_, np.linspace(T_[0], T_[-1], 40), ext) + .0045) / (1 if hi else math.cos((T_[1] - T_[0]) / 2) ** .8); g = np.c_[c[0] + r * np.cos(T_), y + tl * r * np.cos(T_), c[1] + r * np.sin(T_)]; e0, e1 = (g[0, 0] - .005, g[0, 1]), (g[-1, 0] + .005, g[-1, 1]); g = np.vstack([[e0[0] - .020, e0[1], edge_(e0[0] - .020, e0[1])], [*e0, edge_(*e0) - .003], g, [*e1, edge_(*e1) - .003], [e1[0] + .020, e1[1], edge_(e1[0] + .020, e1[1])]]); g = spline(g, 64) if hi else g; tg = un(np.gradient(g, axis=0) * [1, 0, 1]); nn = np.c_[tg[:, 2], 0 * tg[:, 0], -tg[:, 0]]; nn *= np.sign((nn * (g - [c[0], y, c[1]])).sum()); Yv = np.array([0, 1., 0])      # one side for the whole band: it never turns over
            pr = [(-hw, 0), (-hw, .0045), (hw, .0045), (hw, 0)] if not hi else [(hw * np.cos(q), .0022 + .0026 * np.sign(np.sin(q)) * abs(np.sin(q)) ** .4) for q in np.linspace(0, 2 * np.pi, 20, endpoint=False)]
            rows = np.array([[g[i] + Yv * p[0] + nn[i] * p[1] for p in pr] for i in range(len(g))]); v, f = grid(rows, cap0=True, cap1=True); m.add(f'Strap{j}', v, outward(v, f), STRAP)
    return m
_s = spear(False); _z = np.linspace(-.11, .11, 9); _g = tube(np.c_[.004 * np.sin(5 * _z), .005 * np.sin(3.1 * _z + .4) - .005 * math.sin(.4), _z], RG, 12, up=(0, 1, 0)); PARTS = [('Grip', _g[0], _g[1], WOOD)] + [(n, q[0], q[1], q[2]) for n, q in _s.p.items()]
