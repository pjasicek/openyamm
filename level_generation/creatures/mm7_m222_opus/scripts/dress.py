"""Clothing as shells of the body: every piece is a region of the skin (fields that are positive inside), cut along its hems, moved out along the skin and closed with a turned-in
hem. The same functions make the detailed and the game mesh, so both have the same outline. Heights in metres; her left is +x."""
import numpy as np
from shapes import *
UP_R, UP_L, TORN = .222, .112, .176                          # along the upper arm from the shoulder joint: end of the right sleeve, of the left sleeve, of the green cloth below it
GLOVE = .030                                                # along the forearm from the elbow: gloves and gauntlets from here on
class Mesh:
    """X positions, N normals of the bare skin, W weights, F triangles; clip() keeps the side where a field is positive."""
    def __init__(s, X, N, W, F): s.X, s.N, s.W, s.F = X, N, W, F
    def clip(s, g):
        P_, T, _ = split(s.F, g); n = len(s.X); X, N, W = s.X, s.N, s.W
        if len(P_): a, b, t = P_[:, 0].astype(int), P_[:, 1].astype(int), P_[:, 2:]; mix = lambda A: np.vstack([A, A[a] * (1 - t) + A[b] * t]); X, N, W = mix(X), unit(mix(N)), mix(W); g = np.r_[g, np.zeros(len(P_))]
        T = T[g[T].max(1) > 0]; T = T[g[T].min(1) >= 0]; u, inv = np.unique(T, return_inverse=True); return Mesh(X[u], N[u], W[u], inv.reshape(-1, 3))
def base(K, hi):
    """Skin to cut from: the finer mesh or the cage, the chest under the mail smoothed (mail hangs over it, it does not follow every form)."""
    if hi: V, F, W, E = K.V, K.f, K.w, K.F1
    else: V, F, W, E = K.B, tris(K.F), K.W, K.F
    return Mesh(V, normals(V, E), W, F), E
def over(K, V, E, hi):
    """The skin with the front of the chest bridged and smoothed: what the mail lies on. The front is read as a height field, blurred, and laid back on the points."""
    if not hasattr(K, 'chest'):
        from scipy.ndimage import gaussian_filter as gf, maximum_filter as mf
        xs, zs = np.linspace(-.24, .24, 121), np.linspace(1.04, 1.36, 81); X, Z = np.meshgrid(xs, zs); O = np.stack([X, 0 * X - 1, Z], -1); Y = K.cast(O, np.broadcast_to([0, 1., 0], O.shape), K.torso, far=False) - 1; Y = np.where(np.isfinite(Y), Y, .0); K.chest = (xs, zs, np.minimum(gf(Y, 5.2), gf(gf(Y, 2.), (1, 8))) - .0030)
    from scipy.ndimage import map_coordinates as mc
    xs, zs, H = K.chest; x, y, z = V.T; N = normals(V, E); m = ss(1.095, 1.185, z) * ss(1.280, 1.240, z) * ss(.0, -.05, y) * ss(.150, .100, np.abs(x)); h = mc(H, [(z - zs[0]) / (zs[1] - zs[0]), (x - xs[0]) / (xs[1] - xs[0])], order=1, mode='nearest'); Y = np.c_[x, y + m * (h - y), z]; A = smoother(len(V), E); k = (ss(1.12, 1.17, z) * ss(1.325, 1.29, z) * ss(.0, -.03, y) * ss(.19, .165, np.abs(x)))[:, None]
    for _ in range(26 if hi else 7): Y = Y + .6 * k * (A @ Y - Y)
    return Y
class Fields:
    """All region fields at points X with MakeHuman weights W."""
    def __init__(s, K, X, W):
        J = K.J; g = K.of; s.X = X; x, y, z = X.T; s.ang = np.degrees(np.arctan2(x, -(y - .012))); a = np.abs(s.ang); s.front = np.cos(np.radians(s.ang)); arm = g(W, 'upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); s.arm = arm; s.side = np.sign(x + 1e-9); s.u, s.v = {}, {}
        u = np.zeros(len(X)); v = np.zeros(len(X))
        for q, sg in (('.L', 1), ('.R', -1)): m = x * sg > 0; A, E, Wr = J['upperarm01' + q][0], J['lowerarm01' + q][0], J['wrist' + q][0]; u[m] = (X[m] - A) @ unit(E - A); v[m] = (X[m] - E) @ unit(Wr - E); s.LU, s.LV = np.linalg.norm(E - A), np.linalg.norm(Wr - E)
        far = ss(.05, .35, arm); s.u = np.where(arm > .05, u, -.05) ; s.v = np.where(arm > .3, v, -.2); s.isarm = arm > .3
        # neck line: height of the inner and outer edge of the collar by the angle round the neck
        s.zin = np.interp(a, [0, 14, 30, 60, 90, 180], [1.316, 1.334, 1.362, 1.386, 1.394, 1.396]); s.zout = np.interp(a, [0, 14, 30, 60, 90, 180], [1.281, 1.303, 1.332, 1.360, 1.367, 1.366]); s.neck = z - s.zin; s.collar = z - s.zout
        pt = np.exp(-(x / .020) ** 2)                        # the points of the green cloth in front and behind
        s.mail_z = z - (1.092 + .006 * np.cos(3 * np.radians(s.ang))); s.green_z = z - (1.060 - .030 * np.maximum(1 - np.abs(x) / .036, 0)); s.sl = np.where(x > 0, UP_L, UP_R) - s.u
        s.trunk_top = 1.000 - z; s.trunk_leg = z - (.800 - .026 * ss(.075, .030, np.abs(x))); s.wrap = .738 - z; s.shin = .392 - z; s.legs = g(W, 'upperleg', 'lowerleg', 'foot', 'toe')

def shells(K, hi, only=None):
    """name -> Mesh with X moved out, and .hem = list of (depth, width) for the edges that are turned in. The skin under a hem goes on for a stretch, so nothing is seen through."""
    M, E = base(K, hi); O = Mesh(over(K, M.X, E, hi), M.N, M.W, M.F); o = {}
    def cut(M, *fs):
        for f in fs: M = M.clip(f(Fields(K, M.X, M.W)))
        return M
    body = lambda F: np.where(F.isarm, -1., 1.); arm = lambda sg: (lambda F: np.where(F.isarm, 1., -1.) * F.side * sg)
    pick = lambda M, m: Mesh(M.X, M.N, M.W, M.F[m(Fields(K, M.X, M.W))[M.F].all(1)])
    torn = lambda F: TORN + .006 * np.sin(5 * F.ang * .06 + F.X[:, 2] * 40) - F.u
    J = [('head', cut(pick(M, lambda F: ~F.isarm & (F.X[:, 2] > 1.2)), lambda F: F.neck + .008), 0., 0),
         ('collar', cut(pick(M, lambda F: ~F.isarm & (F.X[:, 2] > 1.2)), lambda F: F.collar + .012, lambda F: -F.neck), .0054, 1),
         ('mail', cut(O, lambda F: -F.collar, lambda F: np.where(F.isarm, 1., F.mail_z), lambda F: np.where(F.arm > .2, F.sl, 1.)), .0062, 1),
         ('sash', cut(pick(M, lambda F: ~F.isarm & (F.X[:, 2] > .9)), lambda F: .016 - F.mail_z, lambda F: F.green_z), .0036, 1),
         ('rag', cut(pick(M, lambda F: F.isarm & (F.side > 0)), lambda F: .014 - F.sl, torn), .0046, 1),
         ('belly', cut(pick(M, lambda F: ~F.isarm & (F.X[:, 2] > .9)), lambda F: .012 - F.green_z, lambda F: .012 - F.trunk_top), 0., 0),
         ('arm_L', cut(pick(M, lambda F: F.isarm & (F.side > 0)), lambda F: F.u - TORN + .020, lambda F: GLOVE + .020 - F.v), 0., 0),
         ('arm_R', cut(pick(M, lambda F: F.isarm & (F.side < 0)), lambda F: F.u - UP_R + .012, lambda F: GLOVE + .020 - F.v), 0., 0),
         ('trunks', cut(pick(M, lambda F: ~F.isarm), lambda F: F.trunk_top, lambda F: F.trunk_leg), .0058, 1),
         ('thigh', cut(pick(M, lambda F: ~F.isarm), lambda F: .016 - F.trunk_leg, lambda F: .008 - F.wrap), 0., 0),
         ('wrap', cut(pick(M, lambda F: ~F.isarm), lambda F: F.wrap, lambda F: .020 - F.shin), .0034, 1),
         ('glove', cut(pick(M, lambda F: F.isarm), lambda F: F.v - GLOVE), .0014, 0)]
    for n, m, off, hem in J:
        if only and n not in only: continue
        F = Fields(K, m.X, m.W); d = np.full(len(m.X), off)
        if n == 'trunks': d = d + .0050 * ss(.045, .0, F.trunk_leg) + .0025 * ss(.10, .02, np.abs(m.X[:, 0])) * ss(.03, .0, F.trunk_leg)          # they stand off a little at the leg
        if n == 'collar': d = .0026 + .0030 * ss(-.002, .012, F.collar)          # over the skin at the neck, under the mail at its lower edge
        if n == 'mail': d = d + .0022 * ss(.030, 0, F.mail_z) + .0022 * ss(.030, 0, np.where(F.arm > .2, F.sl, 1)) + .002 * ss(.10, .25, F.arm)
        if n == 'glove': d = d * ss(.95, .80, 0) if False else d + .0010 * ss(.20, .10, F.v)
        if n == 'wrap' and hi: d = d + wrap_folds(m.X)
        m.S = m.X; m.X = m.X + m.N * d[:, None]
        if n == 'trunks': m.X = seat(m, hi)
        m.off = d + np.linalg.norm(m.X - m.S - m.N * d[:, None], axis=1); m.hem = hem; o[n] = m
    return o
def seat(m, hi):
    """The mail of the trunks spans the seat and the front between the thighs instead of following the body into every fold; each half stays on its own side of the middle."""
    X = m.X.copy(); A = smoother(len(X), m.F); x, y, z = m.S.T; back = ss(.0, .03, y) * ss(.085, .045, np.abs(x)) * ss(.800, .825, z) * ss(.985, .96, z); front = ss(-.02, -.05, y) * ss(.075, .04, np.abs(x)) * ss(.800, .83, z) * ss(.985, .96, z); sg = np.where(np.abs(x) < 1e-6, 0., np.sign(x))
    for _ in range(260 if hi else 70):
        Y = A @ X; g = np.where(y > 0, np.maximum(Y[:, 1] - X[:, 1], 0) * back, np.minimum(Y[:, 1] - X[:, 1], 0) * front); X[:, 1] += g; k = np.maximum(back, front)[:, None] * .3; X[:, [0, 2]] += (k * (Y - X))[:, [0, 2]]; X[:, 0] = np.where(sg == 0, 0, np.where(X[:, 0] * sg < .0006, .0006 * sg, X[:, 0]))
    return X
def wrap_folds(X):
    """Cross folds of the leather leg wraps: sharp little ridges round the leg, closer at the knee."""
    a = np.arctan2(X[:, 0] * np.sign(X[:, 0]) - np.interp(X[:, 2], [.40, .848], [.146, .094]), -X[:, 1]); z = X[:, 2]; s = np.where(X[:, 0] > 0, 0., 1.7); p = z * 150 + 1.6 * np.sin(a + s) + 1.1 * np.sin(2 * a + 9 * z + s) + .8 * np.sin(z * 37 + s); w = 1 - np.abs(np.sin(p / 2)); return .0036 * w ** 1.5 * ss(.61, .57, z)
def loops(F):
    """Open edges of a triangle mesh as closed loops of vertices, in the direction of the faces."""
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); s = {(int(a), int(b)) for a, b in e}; nx = {}
    for a, b in s:
        if (b, a) not in s: nx.setdefault(a, []).append(b)
    o = []
    while nx:
        a = next(iter(nx)); L = [a]
        while True:
            b = nx[a].pop()
            if not nx[a]: del nx[a]
            if b == L[0]: break
            L.append(b); a = b
            if a not in nx: break
        o.append(L)
    return o
def hem(X, N, W, F, back, deep, off, keep=lambda p: True):
    """Turns the open edges of a shell in: a rim `back` thick and an inner strip `deep` long that ends on the skin (off: how far the shell stands off it), with their own points so
    the edge is sharp. N: normals of the skin."""
    V, NN, WW, T = [X], [N], [W], [F]; n = len(X); inn = np.zeros((len(X), 3)); c = np.zeros(len(X))
    for i in range(3): np.add.at(inn, F[:, i], X[F].mean(1) - X[F[:, i]]); np.add.at(c, F[:, i], 1)
    for L in loops(F):
        if len(L) < 3 or not keep(X[L].mean(0)): continue
        L = np.array(L); k = len(L); T_ = unit(np.roll(X[L], -1, 0) - np.roll(X[L], 1, 0)); u = np.cross(N[L], T_); u = u * np.sign((u * inn[L]).sum(1).mean()); a = X[L]; b = a - N[L] * back; d = a + unit(u) * deep - N[L] * (off[L] - .0006)[:, None]; V += [a, b, d]; NN += [N[L]] * 3; WW += [W[L]] * 3; i = np.arange(k); j = (i + 1) % k
        for p, q in ((0, 1), (1, 2)): A, B = n + p * k, n + q * k; T += [np.c_[B + i, A + j, A + i][:, [0, 1, 2]], np.c_[B + i, B + j, A + j]]
        n += 3 * k
    return np.vstack(V), np.vstack(NN), np.vstack(WW), np.vstack(T)
