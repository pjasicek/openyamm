"""The hard and small parts: claws, eyes, teeth, tongue, whiskers, tail, feet, boots with lacing. Detailed mesh and game mesh each -> work/parts/<Name>.npz. Built on his left side and mirrored."""
import sys
from sdf import *
import body as B, head as H
from nb import W, P, Part, normals, pad, tris, volume, flip, thin, Cage
M3 = np.array([-1., 1, 1]); w = lambda v: np.asarray(v, float) * [1, -1, 1]
def mirror(v, f): return np.vstack([v, v * M3]), np.vstack([pad(f), np.where(pad(f) >= 0, flip(f) + len(v), -1)])
def out(v, f):
    f = pad(f); return f if volume(v, f) > 0 else flip(f)
def sweep(c, up, wd, hu, hd, S, tip=True, pw=2., phase=0.):
    """Rings along c; widths per ring. Closed at the tip by one point, open at the root."""
    c = np.asarray(c, float); t = unit(np.gradient(c, axis=0)); n = unit(up - (np.broadcast_to(up, t.shape) * t).sum(1)[:, None] * t); b = np.cross(t, n); a = (np.arange(S) + phase) / S * 2 * np.pi; cs, sn = np.cos(a), np.sin(a); e = 2 / pw; X = np.sign(sn) * np.abs(sn) ** e; Y = np.sign(cs) * np.abs(cs) ** e; n_ = len(c) - (1 if tip else 0)
    r = np.array([c[i] + np.outer(X * wd[i], b[i]) + np.outer(Y * np.where(Y > 0, hu[i], hd[i]), n[i]) for i in range(n_)]); v = r.reshape(-1, 3); f = [(i * S + k, i * S + (k + 1) % S, (i + 1) * S + (k + 1) % S, (i + 1) * S + k) for i in range(n_ - 1) for k in range(S)]
    if tip: v = np.vstack([v, c[-1]]); f += [((n_ - 1) * S + k, (n_ - 1) * S + (k + 1) % S, len(v) - 1, -1) for k in range(S)]
    return v, out(v, np.array(f))
def join(L):
    V, F, o = [], [], 0
    for v, f in L: f = pad(f); V.append(v); F.append(np.where(f >= 0, f + o, -1)); o += len(v)
    return np.vstack(V), np.vstack(F)
def put(name, D, G, m, mir=True):
    d, g = join(D), join(G)
    if mir: d, g = mirror(*d), mirror(*g)
    q = Part(name, d[0], d[1], [m] * len(d[1]), g[0], g[1], [m] * len(g[1])).save(); T, s = tris(q.lf); print(f'{name}: game {len(T)} triangles, detailed {len(q.f)}'); return q
def claw(c, s, r, up, S, hollow=True):                       # root width r; higher than wide, tapering late, hollow below
    k = (1 - s ** 1.7) * (1 - .12 * s) + .02; return sweep(c, up, r * .78 * k, r * .92 * k, r * (.95 if hollow else 1.) * k, S, pw=2.2)
def claws():
    D, G = [], []
    for k in '1240':
        c, s = B.claw_pts(k); r = B.FR[k][3] * 1.04; up = -B.up_of(unit(B.FING[k][3] - B.FING[k][2])) * -1; hh = B.HAND
        W_ = lambda x: w(B.hw(x)); u = w(up @ hh); D.append(claw(W_(c), s, r, u, 14)); i = [0, 9, 17, 25]; G.append(claw(W_(c[i]), s[i], r * 1.04, u, 5))
    put('HandClaws', D, G, 'claw'); D, G = [], []
    for k in 'abcd':
        c, s = B.toe_claw(k); r = B.TOES[k][1][2] * .86; u = np.array([0, 0, 1.]); D.append(claw(w(c), s, r, u, 14)); i = [0, 9, 18, 25]; G.append(claw(w(c[i]), s[i], r * 1.04, u, 5))
    put('ToeClaws', D, G, 'claw')
def eyes():
    v, f = surface(lambda p: ball(p, w(H.to(H.EYE) * [1, -1, 1]) if False else H.to(H.EYE), H.ER), H.to(H.EYE) - .03, H.to(H.EYE) + .03, .002); a = w(H.EOUT)
    def cap(n, r):
        t, u, b = a, unit(np.cross(a, [0, 0, 1.])), None; b = np.cross(t, u); V = [H.to(H.EYE) + t * H.ER]; F = []
        for i in range(1, r + 1): an = np.radians(82) * i / r; V += [H.to(H.EYE) + H.ER * (np.cos(an) * t + np.sin(an) * (np.cos(x) * u + np.sin(x) * b)) for x in np.arange(n) / n * 2 * np.pi]
        for k in range(n): F.append((0, 1 + k, 1 + (k + 1) % n, -1)); F += [(1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n) for i in range(r - 1)]
        return np.array(V), out(np.array(V), np.array(F))
    put('Eyes', [cap(28, 9)], [cap(8, 2)], 'eye')
def curve(a, b, bulge, n): s = np.linspace(0, 1, n)[:, None]; return a * (1 - s) + b * s + bulge * 4 * s * (1 - s)
def mouth():
    D, G, D2, G2 = [], [], [], []; T = lambda x: H.to(np.asarray(x, float)); u = np.array([0, -1., 0])
    def tooth(root, tip, r0, bulge, lst, lsg, flat=1., S=12):
        c = curve(T(root), T(tip), np.array([0, -bulge, 0]), 14); s = np.linspace(0, 1, 14); k = (1 - .45 * s) * np.where(s > .82, ((1 - s) / .18).clip(0) ** .6 * .9 + .1, 1.); lst.append(sweep(c, u, r0 * k, r0 * flat * k, r0 * flat * k, S, pw=2.6)); i = [0, 7, 11, 13]; lsg.append(sweep(c[i], u, r0 * k[i] * 1.03, r0 * flat * k[i], r0 * flat * k[i], 4, pw=2.6, phase=.5))
    # long upper incisors, hanging from under the nose; the lower pair stands up to meet them
    tooth((.0078, .574, 1.302), (.0068, .553, 1.238), .0078, .0075, D, G, .80); tooth((.0062, .517, 1.241), (.0054, .528, 1.281), .0062, .0035, D2, G2, .80)
    up = [(.0165, .562, 1.299, .018, .0040), (.0205, .540, 1.301, .016, .0038), (.0235, .515, 1.303, .015, .0038), (.0255, .490, 1.305, .014, .0040), (.0268, .465, 1.306, .012, .0042)]
    lo = [(.0125, .512, 1.245, .015, .0036), (.0165, .496, 1.251, .015, .0036), (.0200, .477, 1.257, .015, .0038), (.0225, .457, 1.264, .013, .0040), (.0240, .438, 1.272, .010, .0042)]
    for a_, b_, hh, o1, o2 in (((.0262, .468, 1.3085), (.0272, .430, 1.3080), .0060, D, G), ((.0232, .456, 1.2650), (.0248, .428, 1.2750), .0054, D2, G2)):      # a gap behind the incisors, then only a hint of the molars far back
        c = curve(T(a_), T(b_), np.zeros(3), 24); s = np.linspace(0, 1, 24); k = np.sqrt(np.clip(1 - (2 * s - 1) ** 6, .03, 1)) * (.86 + .14 * np.abs(np.cos(s * np.pi * 3))); lst, lsg = o1, o2; z_ = np.array([0, 0, 1.]); lst.append(sweep(c, z_, .0036 * k, hh * k, hh * k, 12, pw=2.8)); i = [0, 3, 12, 20, 23]; lsg.append(sweep(c[i], z_, .0037 * k[i], hh * k[i], hh * k[i], 4, pw=2.8, phase=.5))
    for x, y, z, l_, r in (): tooth((x, y, z + .006), (x - .001, y - .004, z - l_ - .003), r * 1.08, .001, D, G)
    put('UpperTeeth', D, G, 'tooth'); put('LowerTeeth', D2, G2, 'tooth')
    c = spline([T((0, .395, 1.283)), T((0, .43, 1.276)), T((0, .465, 1.268)), T((0, .497, 1.262)), T((0, .518, 1.262)), T((0, .526, 1.260))], 30); s = np.linspace(0, 1, 30); wd = .0165 * (1 - .28 * s) * np.sqrt(np.clip(1 - s ** 6, .02, 1)); z = np.array([0, 0, 1.]); d = sweep(c, z, wd, wd * .40, wd * .40, 20, pw=2.3); i = [0, 10, 19, 25, 29]; g = sweep(c[i], z, wd[i], wd[i] * .40, wd[i] * .40, 5, pw=2.3)
    n = normals(*d); v = d[0] - n * (.0022 * np.exp(-(d[0][:, 0] / .0022) ** 2) * (n[:, 2] > .3))[:, None]; put('Tongue', [(v, d[1])], [g], 'tongue', False)
def whiskers():
    """from both cheeks to the sides and forward, spread like a fan, the lowest hanging"""
    rng = np.random.default_rng(5); D, G = [], []; f_ = lambda q: H.field(H.to(q[None]))[0]
    for side in (1, -1):
        for k, (row, col, el, az, L_) in enumerate(((0, 0, 24, 40, .105), (0, 1, 14, 66, .125), (0, 2, 26, 84, .115), (1, 0, 0, 30, .110), (1, 1, -4, 56, .135), (1, 2, 4, 80, .130), (2, 0, -28, 34, .095), (2, 1, -24, 62, .120), (2, 2, -16, 90, .115))):
            y = .598 - .0135 * col + rng.uniform(-.002, .002); z = 1.3265 - .0085 * row + .002 * col; x = np.linspace(.060, .005, 200); v = H.field(H.to(np.c_[x, np.full(200, y), np.full(200, z)])); x0 = x[np.argmax(v < 0)]
            e, a_ = np.radians(el + rng.uniform(-5, 5)), np.radians(az + rng.uniform(-6, 6)); dr = np.array([np.sin(a_) * np.cos(e), np.cos(a_) * np.cos(e), np.sin(e)]); L_ = L_ * rng.uniform(.9, 1.1); s = np.linspace(0, 1, 16)
            c = np.array([x0, y, z]) + np.outer(s * L_ - .005, dr) + np.outer(L_ * s ** 2.2, [0, -.16, -.20 - .10 * row]); c = H.to(c) * [side, 1, 1]; rad = .0014 * (1 - s) ** .8 + .0002; D.append(sweep(c, np.array([0, 0, 1.]), rad, rad, rad, 6)); i = [0, 7, 15]; G.append(sweep(c[i], np.array([0, 0, 1.]), rad[i] * 1.5, rad[i] * 1.5, rad[i] * 1.5, 3))
    put('Whiskers', D, G, 'whisker', False)
def tail():
    v, f = surface(lambda p: B.tail(B.sp(p)), [-.09, .10, .40], [.09, .95, 1.05], .0028, sym=True, verbose='tail'); v = relax(v, f, 1); keep = v[pad(f)].mean(1)[:, 1] > .165; f = pad(f)[keep]
    n = 25; s = np.linspace(.055, 1, n) ** 1.; k = (s * (len(B.TAILT.c) - 1)).round().astype(int); c = w(B.TAILT.c[k]); r = B.TAILT.w[k]; G = []; S = 8; vv, ff = sweep(c, np.array([0, .3, 1.]), r, r * .95, r * .95, S)
    Part('Tail', v, f, ['tail'] * len(f), vv, ff, ['tail'] * len(ff)).save(); print('Tail game', len(tris(ff)[0]))
def feet():
    b = [np.array([-.08, -.02, -.01]), np.array([.36, .30, .20])]; f_ = lambda p: B.foot(B.sp(p)); v, f = surface(f_, [.06, -.13, -.01], [.33, .22, .20], .0025, verbose='foot'); v = relax(v, f, 1); f = pad(f); q = (v[f].mean(1) * [1, -1, 1] - B.fw(0, 0, 0)); al = q @ B.FD; f = f[al > -.020]; use = np.unique(f); r = np.full(len(v), -1); r[use] = np.arange(len(use)); v, f = v[use], r[f]
    vc, fc = surface(f_, [.06, -.13, -.01], [.33, .22, .20], .005); vc = relax(vc, fc, 1); fc = pad(fc); al = (vc[fc].mean(1) * [1, -1, 1] - B.fw(0, 0, 0)) @ B.FD; fc = fc[al > -.004]; us, t, _ = thin(vc, fc, 370, lambda p: ss(.05, .09, (p * [1, -1, 1] - B.fw(0, 0, 0)) @ B.FD) * (.4 + .6 * ss(.01, .03, p[:, 2])))
    return put('Toes', [(v, f)], [(vc[us], np.c_[t, np.full(len(t), -1)])], 'toe')
if __name__ == '__main__':
    for n in (sys.argv[1:] or ('claws', 'eyes', 'mouth', 'whiskers', 'tail', 'feet')): globals()[n]()
