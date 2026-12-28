"""Leather boots open at the toes, with a slit in front that white laces close crosswise -> parts Boots, Laces (his left side, mirrored)."""
import sys
from sdf import *
import body as B
from nb import W, normals, pad, thin, tris
from parts import put, sweep, w, out
TOP, OPEN = .370, .082
def al(q): r = q - B.fw(0, 0, 0); return r @ B.FD, r @ B.FS
def form(q):                                                    # what the leather lies on
    d = smin(smin(B.FOOT(q), cone(q, B.A0, B.fw(-.03, 0, .05), .031, .030), .035), B.LEG(q), .025); d = smin(d, B.foot(q) + 0., .012); return smax(d, q[:, 2] - .47, .01)
def front(q):
    """angle round the shin and instep, 0 in front, + outside; and the height along the lacing"""
    a, s = al(q); z = q[:, 2]; k = np.clip((B.K0[2] - z) / (B.K0[2] - B.A0[2]), 0, 1.0)[:, None]; c = B.K0 + (B.A0 - B.K0) * k; r = q - c; return np.arctan2(r @ B.FS, r @ B.FD)
NZ = lambda x, y, z: (np.sin(61 * x + 23 * z + 1.3) + np.sin(47 * y - 71 * z + .4) + np.sin(39 * x - 58 * y + 2.2)) / 3
def wrinkle(q):
    a, s = al(q); z = q[:, 2]; th = front(q); o = np.zeros(len(q))
    for z0, amp, tilt, ph, wd in ((.112, .0052, .010, .3, .0085), (.134, .0044, -.013, 1.7, .0080), (.158, .0036, .009, 2.6, .0090), (.187, .0030, -.016, 4.1, .0100), (.214, .0024, .012, 5.0, .0100), (.092, .0040, -.010, 3.3, .0075), (.250, .0026, -.012, 1.1, .0095), (.292, .0024, .010, 3.0, .010), (.330, .0020, -.010, 5.6, .010)):      # folds where the ankle bends, slanting, never all the way round
        h = z - z0 - tilt * np.sin(th + ph) - .0035 * np.sin(2.7 * th + ph * 2.3); o -= amp * np.exp(-(h / wd) ** 2) * (.35 + .65 * ss(-.6, .7, np.cos(th - ph)))
    return o + .0012 * NZ(q[:, 0], q[:, 1], z)
def outer(q, detail=True):
    a, s = al(q); z = q[:, 2]; d = smin(form(q), cone(q, B.fw(*B.TOES['d'][0][0]), B.fw(*B.TOES['d'][0][1]), .0200, .0195), .010) - .0100 - .0165 * ss(.11, .20, z) + .0220 * ss(.275, .345, z)
    if detail: d = d - wrinkle(q)
    # no sole and no heel block: soft leather, rounded where it meets the ground
    th = front(q); m = ss(.078, .104, z); wd = .010 + .011 * ss(.09, .30, z); r = np.maximum(np.linalg.norm((q - B.fw(0, 0, 0))[:, :2] - 0, axis=1), .03); slit = np.maximum(np.abs(th) * .045 - wd, -(np.cos(th)))      # the slit in front shows the tongue
    d = d + .0052 * m * (1 - ss(-.002, .0025, slit)) - .0030 * m * np.exp(-((slit - .0045) / .0035) ** 2)
    return d
def boot(p, detail=True):
    q = B.sp(p); a, s = al(q); z = q[:, 2]; d = outer(q, detail)
    edge = a - OPEN - .010 * np.sin(38 * s + 1.) - .006 * np.sin(95 * s + z * 60) - 1.1 * np.maximum(z - .050, 0) - .10 * (z - .045); d = smax(d, edge, .004); P_, r_ = B.TOES['d']; d = smax(d, -(cone(q, B.fw(*P_[0]) + .3 * (B.fw(*P_[1]) - B.fw(*P_[0])), B.fw(*P_[2]), r_[0] + .0035, r_[1] + .0055) - .002 * np.sin(q[:, 2] * 260 + a * 90)), .003)     # the front is torn open, the leather ends in a wavy edge
    top = z - TOP + .010 * np.sin(2 * front(q) + .8) + .004 * np.sin(5 * front(q)) ; d = smax(d, top, .004)
    inn = form(q) - .0022; inn = np.maximum(inn, .055 - z) if False else inn; pocket = np.maximum(inn, -np.maximum(edge + .022, top + .055)); pocket = np.maximum(pocket, .006 - z)
    return smax(np.maximum(d, -z), -pocket, .002)
def tent(c, u, wd, h):
    """a flat lace for the game mesh: a low ridge that lies open on the leather"""
    t = unit(np.gradient(c, axis=0)); n = unit(u - (t @ u)[:, None] * t); b = np.cross(t, n); v = np.stack([c - b * wd - n * wd * .5, c + n * h, c + b * wd - n * wd * .5], 1).reshape(-1, 3); m = len(c); f = np.array([(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(m - 1) for k in range(2)]); q = np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]]); return v, (f if q @ n[0] > 0 else f[:, ::-1])
def laces():
    f_ = lambda q: outer(q, True); D, G = [], []
    def on(z, th, lift):                                        # the point of the leather at height z and angle th
        k = np.clip((B.K0[2] - z) / (B.K0[2] - B.A0[2]), 0, 1.); c = B.K0 + (B.A0 - B.K0) * k; c = np.array([c[0], c[1], z]); dr = np.cos(th) * B.FD + np.sin(th) * B.FS; t = np.linspace(.20, .0, 400); x = c + t[:, None] * dr; v = f_(x); i = np.argmax(v < lift); return x[i], -dr
    zs = [.098, .118, .142, .168, .196, .226, .256, .284]; rng = np.random.default_rng(3); side = lambda z: .42 + .18 * ss(.09, .30, z)
    def lace(pts, r, lifts):
        c = np.array([on(z, th, l_)[0] for (z, th), l_ in zip(pts, lifts)]); c = spline(c, 36); m = c.mean(0); u = unit(B.FD * np.array([1, 1, 1]) + [0, 0, .5]); wd = np.full(36, r); wd[[0, -1]] *= .3; D.append(sweep(w(c), w(u), wd, wd * .62, wd * .62, 8, tip=False)); i = [1, 18, 34]; G.append(tent(w(c[i]), w(u), wd[12] * 1.25, wd[12] * .75))
    for i in range(len(zs) - 1):
        for sgn in (1, -1):
            a, b = side(zs[i]) * sgn, -side(zs[i + 1]) * sgn; n = 7; t = np.linspace(0, 1, n); z = zs[i] + (zs[i + 1] - zs[i]) * t + rng.normal(0, .0012, n); th = a + (b - a) * t; up = .0022 + .0030 * np.exp(-((t - .5) / .16) ** 2) * (sgn > 0); up[[0, -1]] = -.004; lace(list(zip(z, th)), .0037, up)
    # a knot with two short ends on top
    z = zs[-1]; th = side(z)
    for sgn, dz, dth in ((1, -.040, .55), (-1, -.028, -.75)): t = np.linspace(0, 1, 7); lace(list(zip(z - .004 + dz * t ** 1.3, .05 * sgn + dth * t)), .0034, .003 + .004 * t * (1 - t) * 4)
    c, dr = on(z - .004, 0, .004); D.append(blob := None) if False else None
    put('Laces', D, G, 'lace')
def cut(q):
    """< 0 where there is leather: the torn front, the gap for the outer toe, the top; the same lines as in boot()"""
    a, s = al(q); z = q[:, 2]; P_, r_ = B.TOES['d']; edge = a - OPEN - .010 * np.sin(38 * s + 1.) - .006 * np.sin(95 * s + z * 60) - 1.1 * np.maximum(z - .050, 0) - .10 * (z - .045)
    return np.maximum.reduce([edge, -(cone(q, B.fw(*P_[0]) + .3 * (B.fw(*P_[1]) - B.fw(*P_[0])), B.fw(*P_[2]), r_[0] + .0035, r_[1] + .0055) - .002 * np.sin(q[:, 2] * 260 + a * 90)), z - TOP + .010 * np.sin(2 * front(q) + .8)])
def game(target=290, t=.0045):
    """the game boot is one sheet of leather, cut open, thinned with its edges held, then folded back 2.4 cm inside at the openings: a solid shell would tear when it is thinned"""
    from garment import clip, biggest, thicken
    k = np.array([1, -1, 1]); v, f = surface(lambda p: np.maximum(outer(B.sp(p), False), -p[:, 2]), [.055, -.16, -.006], [.335, .24, .400], .0042); v = relax(v, f, 1); T, _ = tris(pad(f)); v, T = biggest(*clip(v, T, -cut(v * k))); u, tt, _ = thin(v, T, target, lambda p: .30 + .30 * np.exp(-((al(p * k)[0] - .085) / .03) ** 2) * ss(.14, .09, p[:, 2])); V, F, _ = thicken(v[u], np.asarray(tt), t, .024, 'boot'); return V, F
if __name__ == '__main__':
    lo, hi = [.055, -.125, -.004], [.335, .24, .400]; v, f = surface(boot, lo, hi, .0022, verbose='boot'); v = relax(v, f, 1)
    vc, tc = game()
    put('Boots', [(v, pad(f))], [(vc, np.c_[tc, np.full(len(tc), -1)])], 'boot'); laces()
    from nb import load, Tree
    q = load('Laces'); b = load('Boots'); t = Tree(b.lv, tris(b.lf)[0]); T_ = tris(q.lf)[0]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    c = connected_components(coo_matrix((np.ones(len(T_) * 2), (np.r_[T_[:, 0], T_[:, 1]], np.r_[T_[:, 1], T_[:, 2]])), shape=(len(q.lv),) * 2), directed=False)[1]; x, j, _ = t.near(q.lv); d = ((q.lv - x) * t.N[j]).sum(1)
    for k in range(c.max() + 1): m = np.flatnonzero(c == k); mid = m[len(m) // 3:2 * len(m) // 3]; q.lv[m] += unit(t.N[j[mid]].mean(0)) * np.clip(.0026 - d[mid].max(), 0, .012)      # a lace lies on the plain leather of the game boot; its ends stay tucked in
    q.save()
    if 'show' not in sys.argv: raise SystemExit
    import shot; from nb import load; N = ['Boots', 'Laces', 'Toes', 'ToeClaws']; shot.COL.update(boot=(.13, .075, .040), lace=(.62, .58, .50), toe=(.46, .26, .18), claw=(.62, .56, .44)); c = w(B.fw(.07, .01, .12)); q2 = lambda v: np.asarray(v) * [1, -1, 1]
    for low in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts(N, low), q2(d), h=1300, center=c, wide=.36)) for d in (B.FD + [0, 0, .12], B.FS + [0, 0, .1], B.FD + B.FS * .8 + [0, 0, .5], -B.FD + [0, 0, .2])]), W / f'tmp/boots{low}.png')
