"""Everything that is not a shell of the skin: chain belt, tassets, straps with buckle, shoulder plate, scabbard, gauntlet cuffs, thigh bands, greaves and steel shoes. Every
part is (V, faces) and takes `hi`: the detailed mesh with its embossing or the game mesh, from the same functions. Metres, her left +x, she looks along -y."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter as gf, maximum_filter as mf
from shapes import *
import dress, fast
class Dressed:
    """Skin with its clothes (detailed), the surface that straps and plates lie on."""
    def __init__(s, K):
        o = dress.shells(K, True); s.K = K; V, F, P_, n = [], [], [], 0; s.names = list(o)
        for i, (k, m) in enumerate(o.items()): V.append(m.X); F.append(m.F + n); P_.append(np.full(len(m.F), i)); n += len(m.X)
        s.V, s.F, s.P = np.vstack(V), np.vstack(F), np.concatenate(P_); s.N = np.vstack([m.N for m in o.values()]); s.arm = np.concatenate([K.of(m.W, 'upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal') for m in o.values()]); s.trunk = s.F[(s.arm[s.F] < .5).all(1)]; s.all = s.F
    def of(s, *k): return s.F[np.isin(s.P, [s.names.index(q) for q in k])]
    def cast(s, O, D, f=None, far=True): return fast.cast(O, D, s.V, s.F if f is None else f, far)
    def gap(s, P_, f=None): return fast.nearest(P_, s.V, s.F if f is None else f, .04)
def orient(V, F, out):
    """Turns all faces if they look the wrong way; out: function point -> outward direction."""
    c = 0.
    for q in F: a = V[list(q)]; c += np.cross(a[1] - a[0], a[2] - a[0]) @ out(a.mean(0))
    return F if c > 0 else [q[::-1] for q in F]
def ring(G, C, e1, e2, n, f, sm=2):
    """Outline of the dressed body round C in the plane e1, e2: angles, directions, radii."""
    a = np.linspace(0, 2 * np.pi, 96, endpoint=False); d = np.cos(a)[:, None] * unit(e1) + np.sin(a)[:, None] * unit(e2); r = G.cast(C, d, f); g = np.isfinite(r); r = np.interp(a, a[g], r[g], period=2 * np.pi)
    for _ in range(sm): r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
    if n < 96: w = 96 // n; r = np.max([np.roll(r, j) for j in range(-(w // 2), w // 2 + 1)], 0)[::w][:n] / np.cos(np.pi / n) ** .5; a, d = a[::w][:n], d[::w][:n]
    return a, d, r
def lathe(G, C, ax, e1, rows, n, f, sm=2):
    """Rings round an axis. rows: (distance along the axis, stand-off or (None, radius factor)); returns V as rings, F, all looking outwards except where a ring runs back."""
    e1 = unit(np.asarray(e1, float) - unit(ax) * (np.dot(e1, unit(ax)))); e2 = np.cross(unit(ax), e1); V = []; ca = {}
    for t, o in rows:
        k = round(t, 5); ca[k] = ca.get(k) or ring(G, C + unit(ax) * t, e1, e2, n, f, sm); a, d, r = ca[k]; V.append(C + unit(ax) * t + d * (r + (o(a) if callable(o) else o))[:, None])
    return np.array(V), a
def thighband(K, G, sg, z, w, th, hi):
    J = K.J; s = '.L' if sg > 0 else '.R'; A, B = J['upperleg01' + s][0], J['lowerleg01' + s][0]; ax = unit(B - A); C = A + ax * ((z - A[2]) / ax[2]); n = 48 if hi else 12; f = G.F[(G.V[G.F][:, :, 0] * sg > 0).all(1) & np.isin(G.P, [G.names.index(q) for q in ('thigh', 'wrap')])]; inn = lambda h: (lambda a: h * (1 - .72 * np.exp(-(np.angle(np.exp(1j * (a - sg * np.pi / 2))) / .85) ** 2))); pr = [(-w / 2, 0), (-w / 2, inn(th)), (0, inn(th * 1.25)), (w / 2, inn(th)), (w / 2, 0)] if hi else [(-w / 2, -.007), (-w * .42, inn(th * .8)), (w * .42, inn(th * .8)), (w / 2, -.007)]; V, _ = lathe(G, C, ax, [0, -1, 0], pr, n, f); F = grid(len(pr), n, True); V = V.reshape(-1, 3); return V, orient(V, F, lambda p: p - C)
def greave(K, G, sg, hi):
    """Steel greave: a riveted collar standing off below the knee, the shin plate with a slight ridge, three black straps, narrow at the ankle where the shoe comes in."""
    s = '.L' if sg > 0 else '.R'; J = K.J; A, B = J['lowerleg01' + s][0], J['foot' + s][0]; ax = unit(B - A); z2t = lambda z: (z - A[2]) / ax[2]; n = 96 if hi else 12; f = K.f[(K.V[K.f][:, :, 0] * sg > 0).all(1) & (K.arm[K.f] < .1).all(1) & (K.V[K.f][:, :, 2] < .47).all(1)]; H = lambda p: G_(K, p); rid = lambda k, h=.0022: (lambda a: k + h * np.exp(-(np.angle(np.exp(1j * a)) / .30) ** 2)); ST = (.262, .212, .162)
    rows = [(.345, .0065), (.383, .0155), (.392, .0185), (.391, .0205), (.352, .0165), (.346, .0105)]
    if hi:
        z = np.linspace(.344, .086, 90); o = np.interp(z, [.086, .10, .20, .30, .344], [.0125, .0085, .0080, .0085, .0095]); 
        for q in ST: o = np.where(np.abs(z - q) < .0085, o + .0032, o)
        rows = [(z2t(.352), -.030)] + [(z2t(a), rid(b, .001)) for a, b in rows] + [(z2t(a), rid(b)) for a, b in zip(z, o)] + [(z2t(.084), .004), (z2t(.096), -.032)]
    else:
        q = [(ST[0] + .009, .0122), (ST[0] - .009, .0122), (ST[1] + .009, .0120), (ST[1] - .009, .0120), (ST[2] + .009, .0118), (ST[2] - .009, .0118), (.108, .0090), (.084, .0135), (.086, .0070)]; rows = [(z2t(.352), -.030)] + [(z2t(a), rid(b, .001)) for a, b in rows[:3] + rows[4:5]] + [(z2t(.338), rid(.0100))] + [(z2t(a), rid(b, .0018)) for a, b in q] + [(z2t(.096), -.032)]      # both openings are closed inwards round the leg
    V, a = lathe(H(None), A, ax, [0, -1, 0], rows, n, f, 3); F = grid(len(rows), n, True); V = V.reshape(-1, 3); k = len(F) // 2; q = V[list(F[k])]; F = F if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - (A + ax * ((q.mean(0) - A) @ ax))) > 0 else [x[::-1] for x in F]; out = [(V, F)]
    if hi:                                                 # rivets of the collar, buckles and lacing rings down the outer back
        for i in range(10): b = a[(i * 96 // 10 + 5) % 96]; v = V.reshape(len(rows), n, 3)[5, (i * 96 // 10 + 5) % 96]; w = V.reshape(len(rows), n, 3)[4, (i * 96 // 10 + 5) % 96]; p = v * .45 + w * .55; o = unit(p - (A + ax * ((p - A) @ ax))); out.append(dome(p - o * .001, o, [0, 0, 1], .0048, .0048, .0036, 14, 4))
    return join(*out)
class G_:
    """The bare skin with the interface of Dressed."""
    def __init__(s, K, _=None): s.K = K; s.V, s.F = K.V, K.f
    def cast(s, O, D, f=None, far=True): return fast.cast(O, D, s.V, s.F if f is None else f, far)
def dome(c, nrm, up, rx, rz, h, n, rings=2):
    nrm = unit(nrm); s = unit(np.cross(up, nrm)); u = np.cross(nrm, s); a = np.arange(n) * 2 * np.pi / n; V = []
    for k in range(rings): t = k / rings * np.pi / 2; V += [c + (np.cos(t) * (rx * np.cos(x) * s + rz * np.sin(x) * u)) + nrm * h * np.sin(t) for x in a]
    V.append(c + nrm * h); return np.array(V), [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(rings - 1) for i in range(n)] + [((rings - 1) * n + i, (rings - 1) * n + (i + 1) % n, rings * n) for i in range(n)]
SOLE = np.array([(-.80, 0), (-.97, .06), (-1., .22), (-.95, .52), (-.66, .86), (-.24, .985), (0, 1.), (.24, .985), (.66, .86), (.95, .52), (1., .22), (.97, .06), (.80, 0)])
def shoe(K, sg, hi):
    """Steel shoe: a flat sole, upright walls and a rounded upper in overlapping plates from the instep to a broad rounded toe cap; its neck goes up into the greave."""
    s = '.L' if sg > 0 else '.R'; J = K.J; A, T = J['foot' + s][0], J['toe3-3' + s][1]; f = K.f[(K.V[K.f][:, :, 0] * sg > 0).all(1)]; v = K.V[np.unique(f)]; low = v[v[:, 2] < .05]; fw = unit((T - A) * [1, 1, 0]); sd = np.array([-fw[1], fw[0], 0.]); u = (low - A) @ fw; lo = u.min() - .004; L = u.max() + .010 - lo; m = 64 if hi else 9
    k = np.linspace(0, .996, m) if hi else np.array([0, .035, .20, .36, .54, .72, .87, .955, .994]); q = np.linspace(0, 1, 40); mid = gf(np.array([np.mean([((low - A) @ sd)[np.abs(u - lo - L * x) < .02].min(), ((low - A) @ sd)[np.abs(u - lo - L * x) < .02].max()]) for x in np.clip(q, .06, .93)]), 5, mode='nearest')
    w = np.interp(k, [0, .10, .32, .50, .70, .80, 1], [.0385, .0400, .0385, .0430, .0500, .0490, .0440]); h = np.interp(k, [0, .22, .30, .42, .55, .70, .85, 1], [.090, .095, .096, .076, .062, .052, .044, .036]); toe = np.sqrt(np.clip(1 - np.clip((k - .74) / .262, 0, 1) ** 2.3, 0, 1)); heel = np.sqrt(np.clip(1 - np.clip((.10 - k) / .115, 0, 1) ** 2.2, 0, 1)); w = w * toe * heel; h = h * np.clip(toe, 0, 1) ** .55 if False else np.where(k > .74, .010 + (h - .010) * toe ** .75, h)
    if hi: step = sum(np.where(k > x, .0022 * np.exp(-(k - x) / .05), 0) for x in (.40, .52, .64, .76)); w, h = w + step * toe, h + step
    from scipy.interpolate import PchipInterpolator as PI
    if hi: t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(SOLE, axis=0), axis=1))]; y = np.linspace(0, t[-1], 45); se = np.c_[PI(t, SOLE[:, 0])(y), PI(t, SOLE[:, 1])(y)]
    else: se = SOLE[[0, 2, 3, 4, 6, 8, 9, 10, 12]]
    n = len(se); C = A * [1, 1, 0] + np.outer(lo + L * k, fw) + np.outer(np.interp(k, q, mid), sd); lift = .010 * ss(.80, 1., k) + .003 * ss(.05, 0, k); V = C[:, None] + (w[:, None] * se[None, :, 0])[..., None] * sd + ((lift[:, None] + (h - lift)[:, None] * se[None, :, 1]))[..., None] * [0, 0, 1.]
    V = np.vstack([V.reshape(-1, 3), V[0].mean(0), V[-1].mean(0) + fw * .0015]); F = grid(m, n, True); c = m * n; F += [(c, (i + 1) % n, i) for i in range(n)] + [(c + 1, (m - 1) * n + i, (m - 1) * n + (i + 1) % n) for i in range(n)]; F = orient(V, F, lambda p: p - (A * [1, 1, 0] + fw * ((p - A) @ fw) + [0, 0, .03])); nt = 24 if hi else 8; b = np.arange(nt) * 2 * np.pi / nt; tb = np.vstack([A * [1, 1, 0] + [0, 0, z_] + r_ * (np.cos(b)[:, None] * fw + np.sin(b)[:, None] * sd) for z_, r_ in ((.055, .024), (.108, .028))])      # the ankle goes on up into the greave
    return join((V, F), (tb, orient(tb, grid(2, nt, True), lambda p: (p - A) * [1, 1, 0])))
def cuff(K, G, sg, hi):
    """Flared cuff of the gauntlet, drawn up to a point over the elbow, with its own inner side; gold studs in pairs."""
    s = '.L' if sg > 0 else '.R'; J = K.J; A, B = J['lowerarm01' + s][0], J['wrist' + s][0]; ax = unit(B - A); n = 96 if hi else 12; f = K.f[(K.V[K.f][:, :, 0] * sg > 0).all(1) & (K.arm[K.f] > .5).all(1)]; e1 = unit(np.array([sg * .55, .80, .25]))      # towards the point of the elbow
    pt = lambda a: np.exp(-(np.angle(np.exp(1j * a)) / .55) ** 2); m = 26 if hi else 5; t = np.linspace(0, 1, m); H = G_(K); e1 = unit(e1 - ax * (e1 @ ax)); e2 = np.cross(ax, e1); aa = np.arange(n) * 2 * np.pi / n; D = np.cos(aa)[:, None] * e1 + np.sin(aa)[:, None] * e2; q = np.linspace(.0, .125, 26); R = np.array([ring(H, A + ax * x, e1, e2, n, f, 3)[2] for x in q]); R[q < .03] = np.minimum(R[q < .03], R[6] * 1.10); at = lambda x: np.array([np.interp(x[i], q, R[:, i]) for i in range(n)]); V = []
    top = .034 - .046 * pt(aa); bot = .112; o = np.array([.0030, .0062, .0095, .0135, .0190]); sk = lambda k: np.interp(k, [0, .25, .5, .75, 1], o)
    for k in t: x = bot + (top - bot) * k; V.append(A + ax * x[:, None] + D * (at(np.maximum(x, 0)) + sk(k) + (.004 * pt(aa) * k) + ((.0016 * np.exp(-((k - .30) / .02) ** 2) + .0018 * ss(.95, .97, k)) if hi else 0))[:, None])
    for k, w in ((1., .0028), (.55, .0030)): x = bot + (top - bot) * k; V.append(A + ax * (x + .0004)[:, None] + D * (at(np.maximum(x, 0)) + np.maximum(sk(k) + .004 * pt(aa) * k - w, .0020 if k > .9 else .0012))[:, None])
    x = bot + (top - bot) * .5; V.append(A + ax * x[:, None] + D * (at(np.maximum(x, 0)) - .018)[:, None])
    nr = len(V); V = np.array(V); F = orient(V[:m].reshape(-1, 3), grid(m, n, True), lambda p: p - (A + ax * ((p - A) @ ax))); fl = F[0] != grid(m, n, True)[0]; F = grid(nr, n, True); F = [x[::-1] for x in F] if fl else F; out = [(V.reshape(-1, 3), F)]; st = []
    for i in range(6):
        b = (i + .5) * 2 * np.pi / 6; j = b / (2 * np.pi) * n; j0 = int(j) % n; j1 = (j0 + 1) % n; w = j - int(j)
        for k in (.36, .72):
            x = k * (m - 1); r0 = min(int(x), m - 2); g = x - r0; p = (V[r0, j0] * (1 - w) + V[r0, j1] * w) * (1 - g) + (V[r0 + 1, j0] * (1 - w) + V[r0 + 1, j1] * w) * g; d = unit(p - (A + ax * ((p - A) @ ax))); st.append(dome(p - d * .0012, d, ax, .0052, .0052, .0056, 14 if hi else 4, 4 if hi else 1))
    return out[0], join(*st)
BELT = .990                                                 # height of the chain belt in front
def belt(K, G, hi):
    """Chain belt of flat rings round the hips. Game mesh: a band that swells at every ring; the holes are painted."""
    C = np.array([0, .010, BELT + .006]); e1, e2 = unit(np.array([0, -1, -.06])), np.array([1., 0, 0]); f = G.trunk; nr = 22; a, d, r = ring(G, C, e1, e2, 96, f); up = np.cross(e1, e2); up = up * np.sign(up[2])
    at = lambda b: (np.interp(b, a, r, period=2 * np.pi), np.cos(b)[..., None] * e1 + np.sin(b)[..., None] * e2)
    if hi:
        o = []
        for i in range(nr):
            b = np.linspace(0, 2 * np.pi, 25)[:-1]; c = (i + .5) * 2 * np.pi / nr; w = 2 * np.pi / nr * .64; q = c + w * np.cos(b); rr, dd = at(q); o.append(torus_(C + dd * (rr + .0050 + .0022 * np.cos(b) * (1 if i % 2 else -1))[:, None] + up * (.0140 * np.sin(b))[:, None], .0030, 8))
        return join(*o)
    b = np.arange(2 * nr) * np.pi / nr; m = np.arange(2 * nr) % 2 == 1; keep = m | (np.cos(b) > -.35); b, m = b[keep], m[keep]; n = len(b); rr, dd = at(b); rr = np.maximum(rr, np.array([at(b + x)[0] for x in (-.09, .09)]).max(0)); w = np.where(m, 1., .32); o = np.where(m, .0095, .0020)          # every ring of the chain is a swelling of the outline in front and at the sides; behind the rings are only painted
    V = np.concatenate([C + dd * (rr + p)[:, None] + up * (q * w)[:, None] for p, q in ((0 * o - .001, -.0172), (o, -.0095), (o, .0095), (0 * o - .001, .0172))] + [C + dd * (rr - .0220)[:, None] + up * .0120]); return V, orient(V, grid(5, n, True), lambda p: p - C)
def torus_(C, r, k):
    """Closed tube along the ring C."""
    n = len(C); T = unit(np.roll(C, -1, 0) - np.roll(C, 1, 0)); c = C.mean(0); N = unit(C - c); N = unit(N - T * (N * T).sum(1)[:, None]); B = np.cross(T, N); a = np.arange(k) * 2 * np.pi / k; V = (C[:, None] + r * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j) for i in range(n) for j in range(k)]; q = V[list(F[0])]; return V, F if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - C[0]) > 0 else [x[::-1] for x in F]
TAS = {-1: (.088, 1.009, .487), 1: (.092, 1.009, .535)}       # middle line at the bottom, top, lower end; the right one hangs lower
def front_sheet(G, sg):
    """Smooth sheet over the front of hip and thigh (y over x and z) that the tasset is bent to."""
    if not hasattr(G, 'front'): G.front = {}
    if sg not in G.front:
        f = G.F[(G.V[G.F][:, :, 0] * sg > -.02).all(1) & (G.arm[G.F] < .3).all(1)]; xs, zs = np.linspace(-.03, .21, 61), np.linspace(1.02, .44, 146); A, B = np.meshgrid(xs, zs); O = np.stack([sg * A, 0 * A - 1, B], -1); Y = G.cast(O, np.broadcast_to([0, 1., 0], O.shape), f, far=False) - 1; Y = np.where(np.isfinite(Y), Y, .05)
        mid = np.interp(B, [.44, .85, 1.02], [.125, .092, .080]); dx = np.abs(A - mid); front = np.where(dx < .045, Y, np.inf).min(1); front = gf(-mf(gf(-front, 3), 7), 3); cap = front[:, None] + 2.6 * dx ** 2; Y = np.minimum(Y, cap); G.front[sg] = (xs, zs, gf(-mf(-Y, (11, 5)), (6, 2)))
    return G.front[sg]
def tasset(K, G, sg, hi):
    """Long rounded plate over the front of the thigh, hung from the belt: narrow at the top, a raised rim, concentric ribs that follow the rounded end, a small apron at the top."""
    from scipy.ndimage import map_coordinates as mc
    xb, z1, z0 = TAS[sg]; m, n = (150, 61) if hi else (9, 5); v = np.linspace(0, .9995, m) if hi else np.array([0, .10, .24, .42, .60, .76, .885, .960, .991]); u = np.linspace(-1, 1, n); L = z1 - z0; U, W = np.meshgrid(u, v); hw = np.interp(v, [0, .05, .12, .24, .40, .70, 1], [.017, .025, .037, .054, .067, .072, .071]); rd = .066
    e = np.sqrt(np.clip(1 - np.clip((v - (1 - rd / L)) / (rd / L), 0, 1) ** 2.2, 0, 1)); hw = hw * np.maximum(e, .16); xc = np.interp(v, [0, .12, .24, .40, 1], [.111, .102, .093, .088, xb]); X = xc[:, None] + U * hw[:, None]; Z = z1 - L * W; xs, zs, Y = front_sheet(G, sg)
    y = mc(Y, [(zs[0] - Z) / (zs[0] - zs[1]), (X - xs[0]) / (xs[1] - xs[0])], order=1, mode='nearest') - .0095 - .0050 * ss(.0, .10, W) - .0035 * ss(.55, 1., W); off = np.full(y.shape, .0022)
    if hi:
        # raised rim, then ribs that follow the outline one inside the other, fine flutes across between them, as on the sprite
        x_, y_ = U * hw[:, None], W * L; D = shape_dist(x_, y_, hw, v * L); bump = lambda c, w, h: h * np.exp(-((D - c) / w) ** 2); s_ = np.arctan2(np.abs(x_), y_ - (L - rd)); ph = np.where(y_ < L - rd, y_, (L - rd) + (np.pi / 2 - s_) * rd * .75); flute = .5 + .5 * np.cos(ph * 2 * np.pi / .0098); band = lambda a, b: ss(a, a + .0012, D) * ss(b, b - .0012, D)
        off = .0044 * ss(.0004, .0026, D) * ss(.0098, .0072, D) + bump(.0145, .0017, .0024) + .0015 * flute * band(.0175, .0265) + bump(.0295, .0019, .0028) + .0015 * flute * band(.0325, .0415) + bump(.0445, .0019, .0028) + .0014 * (.5 + .5 * np.cos(y_ * 2 * np.pi / .0086)) * band(.0475, .2)
    fr = np.stack([sg * X, y - off, Z], -1).reshape(-1, 3); bk = np.stack([sg * X, y + .0024, Z], -1).reshape(-1, 3); F = orient(fr, grid(m, n), lambda p: np.array([0, -1., 0])); N = m * n; D_ = {(a, b) for x in F for a, b in zip(x, x[1:] + x[:1])}
    edge = [r * n for r in range(m)] + [(m - 1) * n + c for c in range(1, n)] + [r * n + n - 1 for r in range(m - 2, -1, -1)] + list(range(n - 2, -1, -1)); return np.vstack([fr, bk]), F + [tuple(N + i for i in x[::-1]) for x in F] + [(b, a, N + a, N + b) if (a, b) in D_ else (a, b, N + b, N + a) for a, b in zip(edge, edge[1:])]
def shape_dist(X, Y, hw, ys):
    """Distance of the points of the plate from its outline."""
    from scipy.spatial import cKDTree
    k = lambda i, n: np.c_[np.linspace(-hw[i], hw[i], n), np.full(n, ys[i])]; o = np.vstack([np.c_[hw, ys], np.c_[-hw, ys], k(0, 60), k(-1, 30)]); return cKDTree(o).query(np.stack([X, Y], -1).reshape(-1, 2))[0].reshape(X.shape)
VIEW = {'f': lambda a, b: ([a, -1, b], [0, 1., 0]), 'b': lambda a, b: ([a, 1, b], [0, -1., 0]), 'l': lambda a, b: ([1, a, b], [-1., 0, 0]), 'r': lambda a, b: ([-1, a, b], [1., 0, 0]), 't': lambda a, b: ([a, b, 2.2], [0, 0, -1.])}
def ribbon(G, pts, w, th, hi, n_lo, closed=False, gap=.0012, step=.004, dn=.0008):
    """Leather strap laid on the dressed body through points given in views (f front, b back, l r sides, t from above); its cross-section follows the surface."""
    P0 = []; f = G.trunk; md = 'wrap' if closed else 'nearest'
    for vw, a, b in pts: O, D = VIEW[vw](a, b); t = G.cast(np.array([O], float), np.array([D]), f, far=False)[0]; assert np.isfinite(t), (vw, a, b); P0.append(np.array(O) + np.array(D) * t)
    P0 = np.array(P0); P1 = np.vstack([P0, P0[:1]]) if closed else P0; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P1, axis=0), axis=1))]; n = int(s[-1] / step); C = CubicSpline(s, P1, bc_type='periodic' if closed else 'natural')(np.linspace(0, s[-1], n, endpoint=not closed)); k = lambda A, q=3: gf(A, (q, 0), mode=md); nrm = lambda h: unit(k(unit(G.N[f[np.maximum(h, 0)]].sum(1)), 4))
    for _ in range(3):                                     # on the surface everywhere, then smooth along its length
        d, h = G.gap(C, f); C = C - nrm(h) * np.where(h >= 0, d - .001, 0)[:, None]; E = C[[0, -1]].copy(); C = k(C)
        if not closed: C[[0, -1]] = E
    N = nrm(G.gap(C, f)[1]); T = unit(np.roll(C, -1, 0) - np.roll(C, 1, 0)) if closed else unit(np.gradient(C, axis=0)); S_ = unit(np.cross(T, N)); lift = np.zeros(len(C))
    for x in np.linspace(-.5, .5, 7): d, h = G.gap(C + S_ * (w * x), f); lift = np.maximum(lift, np.where(h >= 0, gap - d, 0))
    C = C + N * np.minimum(gf(mf(lift, 7, mode=md), 3, mode=md), .012)[:, None]
    if not hi: i = np.linspace(0, len(C) - (0 if closed else 1), n_lo, endpoint=not closed).astype(int); C, N, S_ = C[i] + N[i] * .0012, N[i], S_[i]
    pr = [(-.5, -dn), (-.5, th), (-.40, th * 1.15), (-.34, th), (.34, th), (.40, th * 1.15), (.5, th), (.5, -dn)] if hi else [(-.5, -dn - .0004), (-.46, th), (.46, th), (.5, -dn - .0004)]; V = np.stack([C + S_ * (w * x) + N * y for x, y in pr], 1); m, c = V.shape[:2]; F = grid(m, c) + ([((m - 1) * c + i, (m - 1) * c + i + 1, i + 1, i) for i in range(c - 1)] if closed else []); V = V.reshape(-1, 3); q = V[list(F[(c - 1) // 2])]; F = [x[::-1] for x in F] if np.cross(q[1] - q[0], q[2] - q[0]) @ N[0] < 0 else F; return (V, F), C, N, S_
def straps(K, G, hi):
    """The baldric of the scabbard: from under the plate over the chest to the buckle, on under the left arm and round the back; a second strap from the left shoulder to the buckle."""
    w = .027; A, C, N, S_ = ribbon(G, [('t', -.092, .010), ('f', -.075, 1.335), ('f', -.036, 1.292), ('f', .004, 1.262), ('f', .060, 1.243), ('f', .112, 1.236), ('l', .010, 1.196), ('b', .100, 1.216), ('b', .040, 1.250), ('b', -.030, 1.300), ('b', -.072, 1.350)], w, .0032, hi, 30, closed=True, gap=.0044, dn=.0040)
    B = ribbon(G, [('b', -.040, 1.306), ('b', .030, 1.345), ('t', .078, .035), ('t', .084, .000), ('f', .070, 1.335), ('f', .038, 1.297), ('f', .006, 1.263)], w, .0030, hi, 13, gap=.0008)[0]; i = np.argmin(np.linalg.norm(C - [0, -.12, 1.262], axis=1)); c, n = C[i] + N[i] * .0052, N[i]; V, F = dome(c, n, S_[i], .0165, .0150, .0055, 40 if hi else 8, 8 if hi else 1)
    if hi: p = V - c; r = np.linalg.norm(p - np.outer(p @ n, n), axis=1); V = V + n * (.0014 * np.cos(r * 2 * np.pi / .0072))[:, None]
    a = A[0]; A = (a - np.array([-.3, 0, .95]) * (.0030 * ss(1.346, 1.362, a[:, 2]) * ss(-.080, -.090, a[:, 0]))[:, None], A[1])      # pressed down under the shoulder plate
    return join(A, B), (V, F)
def plate(K, G, hi):
    """Gold shoulder plate on the right shoulder only: an oval bowl from the root of the neck out over the shoulder, its outer end drawn down to a point, embossed scrolls."""
    c = np.array([-.134, .004, 1.327]); nz = unit(np.array([-.47, -.05, .88])); ex = unit(np.array([-.86, -.02, -.50])); ex = unit(ex - nz * (ex @ nz)); ey = np.cross(nz, ex); m, n = (60, 120) if hi else (4, 14); t = np.linspace(0, 1, m) if hi else np.array([0, .48, .82, 1.]); a = np.arange(n) * 2 * np.pi / n
    if not hasattr(G, 'bowl'):
        q = np.linspace(-.14, .14, 57); A, B = np.meshgrid(q, q, indexing='ij'); O = c + A[..., None] * ex + B[..., None] * ey + nz * .3; Z = .3 - G.cast(O, np.broadcast_to(-nz, O.shape), G.of('mail', 'collar', 'rag'), far=False); cap = .012 - 2.0 * (A ** 2 * .9 + B ** 2 * 1.7); Z = np.where(np.isfinite(Z), Z, -.2); G.bowl = (q, gf(np.maximum(gf(mf(np.maximum(Z, cap - .06), 5), 3), cap - .035), 2))
    from scipy.ndimage import map_coordinates as mc
    q, Z = G.bowl; R = np.stack([np.where(np.cos(a) > 0, .100, .064) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 1.0, .070 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .9], -1); R[:, 0] += .012 * np.maximum(np.cos(a), 0) ** 12; A, B = t[:, None] * R[:, 0], t[:, None] * R[:, 1]; h = mc(Z, [(A - q[0]) / (q[1] - q[0]), (B - q[0]) / (q[1] - q[0])], order=1, mode='nearest') + .0085 + .0030 * ss(.8, 1., t)[:, None] - .0012 * ss(.030, .062, -A)
    if hi:
        r = t[:, None] + 0 * A; sc = np.zeros_like(A)
        for x0, y0, sg_, k in ((.030, .0, 1, 1.), (-.034, .012, -1, .9), (.0, -.034, 1, .8), (.004, .038, -1, .8)): dx, dy = (A - x0) / k, (B - y0) / k; rr = np.hypot(dx, dy); th = np.arctan2(dy * sg_, dx); w = ((rr / .0095 - th / (2 * np.pi)) % 1); sc = np.maximum(sc, np.exp(-((w - .5) / .20) ** 2) * ss(.027, .021, rr))
        h = h + .0030 * ss(.90, .925, r) * ss(1.0, .985, r) + .0022 * sc * ss(.88, .82, r)
    top = c + A[..., None] * ex + B[..., None] * ey + h[..., None] * nz; bk = top - nz * .0030; V = np.vstack([top.reshape(-1, 3), bk[1:].reshape(-1, 3)]); F = orient(top.reshape(-1, 3), grid(m, n, True), lambda p: nz); fl = F[0] != grid(m, n, True)[0]; b0 = m * n; G2 = grid(m - 1, n, True, base=b0); F += G2 if fl else [x[::-1] for x in G2]; rim = [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, b0 + (m - 2) * n + (i + 1) % n, b0 + (m - 2) * n + i) for i in range(n)]; q_ = V[list(rim[0])]; F += rim if np.cross(q_[1] - q_[0], q_[2] - q_[0]) @ (q_.mean(0) - c - nz * .02) > 0 else [x[::-1] for x in rim]; b1 = len(V); V = np.vstack([V, bk[0].mean(0)]); cap = [(b1, b0 + i, b0 + (i + 1) % n) for i in range(n)]; F += orient(V, cap, lambda p: -nz); return V, F
SC = np.array([(-.152, 1.420), (-.114, 1.350), (-.076, 1.270), (-.016, 1.198), (.051, 1.140), (.142, 1.075), (.232, 1.036), (.318, 1.022)])      # the scabbard's line seen from the front: x, z
def scabbard(K, G, hi):
    """Black curved scabbard slanting over the back: mouth with a gold end behind the right shoulder, gold rings, the gold tip out past the left hip."""
    f = G.trunk; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(SC, axis=0), axis=1))]; n = 120 if hi else 13; t = np.linspace(0, 1, n); p = CubicSpline(s / s[-1], SC)(np.linspace(0, 1, 121)); need = np.full(121, -.2)
    for dx, dz in ((0, 0), (.022, 0), (-.022, 0), (0, .022), (0, -.022)): h = 1 - G.cast(np.c_[p[:, 0] + dx, np.ones(121), p[:, 1] + dz], np.tile([0, -1., 0], (121, 1)), f, far=False); need = np.maximum(need, np.nan_to_num(h, nan=-.2))
    u = np.linspace(0, 1, 121); need = need + .0135 + .0055 + .022 * ss(.24, .05, u); best = min(((np.mean(y - need) + 9 * max((need - y).max(), 0) + 3 * max(.140 - y[-1], 0), i, j, k) for i in np.linspace(.06, .20, 29) for j in np.linspace(.06, .20, 29) for k in np.linspace(-.06, .10, 17) for y in [i + (j - i) * u + 4 * k * u * (1 - u)]), key=lambda q: q[0]); _, i, j, k = best; y = i + (j - i) * u + 4 * k * u * (1 - u); C = np.c_[np.interp(t, u, p[:, 0]), np.interp(t, u, y), np.interp(t, u, p[:, 1])]; T, N, B = frames(C, [0, 1., 0]); c = 28 if hi else 7; a = np.arange(c) * 2 * np.pi / c; w = np.interp(t, [0, .9, 1], [.0205, .0155, .0115]); th = np.interp(t, [0, .9, 1], [.0135, .0110, .0085]); bump = np.zeros(n); rings = []; RG = (.17, .32, .47, .62, .77)
    V = (C[:, None] + ((th + bump)[:, None] * np.cos(a))[..., None] * N[:, None] + ((w + bump)[:, None] * np.sin(a))[..., None] * B[:, None]).reshape(-1, 3); F = orient(V, grid(n, c, True), lambda q: q - C[np.argmin(np.linalg.norm(C - q, axis=1))]); rings = []
    def sleeve(prof, close=None):                          # a gold piece round the scabbard: (place along the line 0..1, stand-off)
        v = []
        for q, o in prof: j = min(q, .9999) * (n - 1); i = int(j); g = j - i; x = C[i] * (1 - g) + C[i + 1] * g; tt = unit(T[i] * (1 - g) + T[i + 1] * g); nn = unit(N[i] - tt * (N[i] @ tt)); bb = np.cross(tt, nn); v.append(x + (np.cos(a) * (np.interp(q, t, th) + o))[:, None] * nn + (np.sin(a) * (np.interp(q, t, w) + o))[:, None] * bb)
        v = np.array(v); k = len(v); c0 = v.reshape(-1, 3).mean(0); v = v.reshape(-1, 3); f = grid(k, c, True); ax = lambda y_: y_ - C[np.argmin(np.linalg.norm(C - y_, axis=1))]; mid = f[(k - 1) // 2 * c:(k - 1) // 2 * c + c]; f = f if orient(v, mid, ax)[0] == mid[0] else [y_[::-1] for y_ in f]
        if close is not None: tip = C[0] - T[0] * close if prof[0][0] < .1 else C[-1] + T[-1] * close; e = 0 if prof[0][0] < .1 else (k - 1) * c; v = np.vstack([v, tip]); f += orient(v, [(len(v) - 1, e + i, e + (i + 1) % c) for i in range(c)], lambda y_: tip - c0)
        rings.append((v, f))
    for q in RG: sleeve([(q - .013, .0002), (q - .010, .0042), (q + .010, .0042), (q + .013, .0002)] if hi else [(q - .013, .0004), (q, .0050), (q + .013, .0004)])
    sleeve([(0, .0032), (.012, .0060), (.024, .0042), (.075, .0036), (.085, .0052), (.092, .0002)] if hi else [(0, .0040), (.080, .0045), (.092, .0004)], .001); sleeve([(.862, .0002), (.868, .0048), (.880, .0050), (.888, .0030), (.93, .0040), (.965, .0034), (.985, .0052), (1., .0030)] if hi else [(.862, .0004), (.876, .0050), (1., .0030)], .014)
    return (V, F), join(*rings)
COL = {'belt': (.42, .40, .34), 'tasset_L': (.55, .36, .09), 'tasset_R': (.55, .36, .09), 'straps': (.17, .085, .04), 'buckle': (.55, .36, .09), 'plate': (.55, .36, .09), 'scabbard': (.02, .02, .035), 'rings': (.55, .36, .09), 'cuffs': (.17, .07, .035), 'studs': (.55, .36, .09), 'bands': (.17, .085, .04), 'greave_L': (.36, .36, .39), 'greave_R': (.36, .36, .39), 'shoe_L': (.36, .36, .39), 'shoe_R': (.36, .36, .39)}
def all_(K, G, hi):
    s, b = straps(K, G, hi); sc, rg = scabbard(K, G, hi); c = [cuff(K, G, q, hi) for q in (1, -1)]
    o = {'belt': belt(K, G, hi), 'tasset_L': tasset(K, G, 1, hi), 'tasset_R': tasset(K, G, -1, hi), 'straps': s, 'buckle': b, 'plate': plate(K, G, hi), 'scabbard': sc, 'cuffs': join(c[0][0], c[1][0]), 'studs': join(c[0][1], c[1][1]), 'bands': join(*[thighband(K, G, q, z, w, .0042, hi) for q in (1, -1) for z, w in ((.750, .017), (.600, .017))]), 'greave_L': greave(K, G, 1, hi), 'greave_R': greave(K, G, -1, hi), 'shoe_L': shoe(K, 1, hi), 'shoe_R': shoe(K, -1, hi)}
    o['rings'] = rg
    return o
