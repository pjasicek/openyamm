"""The bow as a machine, LOD0 -> work/bow.npz: v, f, m (material per face), mats, w (weights), jn, jp, par (joints, all with the bow's axes at rest).
Bow frame: origin in the middle of the grip, z along the upper limb, y towards the archer, x to his left. Sizes are read off m628af2, af0, ad0, sa0 (1 px = 8.518 mm; review/stop0/limb_table.txt).
Mechanism: pose(nock) bends both limbs, turns both wheels by the string they pay out and leads the two crossing strings from the wheels' rims to the fingers."""
import sys, numpy as np
from pathlib import Path
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
P = Path(__file__).resolve().parents[1]
JN = ['Bow', 'BowUpper', 'BowUpper2', 'BowUpperTip', 'WheelTop', 'StringTop', 'BowLower', 'BowLower2', 'BowLowerTip', 'WheelBottom', 'StringBottom', 'Nock', 'Arrow']
PAR = [-1, 0, 1, 2, 3, 3, 0, 6, 7, 8, 8, 0, 0]; JX = {n: i for i, n in enumerate(JN)}
RW, RS, SIDE = .049, .0425, .0255                                     # RS is where the string leaves the wheel; the two rods stand at x = +-SIDE
HINGE, WHEEL = np.array([0, -.047, .358]), np.array([0, .179, .707])
ROD = CubicSpline([0, .5, 1], np.array([[-.064, .322], [.034, .508], [.146, .688]]), bc_type=((1, (.17, .40)), (1, (.26, .36))))      # middle line of a rod, (y, z)
HINGE = np.array([0, *ROD(.27)]); MID = np.array([0, *ROD(.77)]); NOCKZ, ARX = .094, .032; BR = lambda z: .179                # rest: the string line runs through both wheel centres
DRAW = .606                                                # grip to nock at full draw, sprite
JP = np.zeros((len(JN), 3))
for s, u in ((1, 'Upper'), (-1, 'Lower')):
    k = [1, 1, s]; JP[JX['Bow' + u]] = HINGE * k; JP[JX[f'Bow{u}2']] = MID * k; JP[JX[f'Bow{u}Tip']] = WHEEL * k; t = 'Top' if s > 0 else 'Bottom'; JP[JX['Wheel' + t]] = JP[JX['String' + t]] = WHEEL * k
JP[JX['Nock']] = [0, .179, NOCKZ]
MATS = ['plate', 'limb', 'wrap', 'brass', 'redwood', 'steel', 'steeldark', 'string', 'shaft', 'feather', 'point']
class Mesh:
    def __init__(s): s.v, s.f, s.m, s.w, s.part = [], [], [], [], []
    def add(s, v, f, m, w, part):
        """One closed piece; faces are turned outwards by its volume. w: joint name or (n,J) weights."""
        v = np.asarray(v, float); f = np.asarray(f, int); t = v[f]; f = f[:, ::-1] if np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() < 0 else f; b = len(s.v)
        if isinstance(w, str): W = np.zeros((len(v), len(JN))); W[:, JX[w]] = 1
        else: W = w
        s.v += list(v); s.w += list(W); s.f += (f + b).tolist(); s.m += [MATS.index(m)] * len(f) if isinstance(m, str) else [MATS.index(x) for x in m]; s.part += [part] * len(f)
def loft(R, caps=(True, True)):
    """Rings of equal count -> vertices, faces, band of each face (-1, -2 for the caps)."""
    n = len(R[0]); v = np.concatenate(R); f, b = [], []
    for i in range(len(R) - 1):
        for k in range(n): a, c = i * n + k, i * n + (k + 1) % n; f += [(a, c, c + n), (a, c + n, a + n)]; b += [i, i]
    for e, on in ((0, caps[0]), (len(R) - 1, caps[1])):
        if on: o = e * n; f += [((o, o + k + 1, o + k) if e == 0 else (o, o + k, o + k + 1)) for k in range(1, n - 1)]; b += [-1 if e == 0 else -2] * (n - 2)
    return v, f, b
def sec(c, t, w, d, n, pw=2.6, ph=.5):                     # superellipse across direction t (in the y-z plane): w along x, d in the plane
    t = np.asarray(t, float) / np.linalg.norm(t); nr = np.array([0, t[2], -t[1]]); a = (np.arange(n) + ph) * 2 * np.pi / n; q = lambda x: np.sign(x) * np.abs(x) ** (2 / pw); return np.asarray(c, float) + np.outer(q(np.cos(a)) * w / 2, [1, 0, 0]) + np.outer(q(np.sin(a)) * d / 2, nr)
def path(pts, rad, n=4, ph=.5, flat=1.):                   # tapered tube through points; ends in a tip when the last radius is 0
    pts = np.asarray(pts, float); t = np.gradient(pts, axis=0); R = []
    for p, q, r in zip(pts, t, rad):
        q = q / np.linalg.norm(q); u = np.cross(q, [1, 0, 0]); u /= np.linalg.norm(u); x = np.cross(u, q); a = (np.arange(n) + ph) * 2 * np.pi / n; R.append(p + np.outer(np.cos(a) * max(r, .0008), x) + np.outer(np.sin(a) * max(r, .0008) * flat, u))
    return loft(R)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def outward(V, F):                                         # one consistent winding over shared edges, starting from the first face
    F = [tuple(int(q) for q in f) for f in F]; edge = {}
    for i, f in enumerate(F):
        for k in range(3): edge.setdefault(frozenset((f[k], f[(k + 1) % 3])), []).append(i)
    assert all(len(x) == 2 for x in edge.values()), ('open edges', sum(len(x) != 2 for x in edge.values())); done = {0}; todo = [0]
    while todo:
        i = todo.pop(); f = F[i]
        for k in range(3):
            a, b = f[k], f[(k + 1) % 3]; o = next(x for x in edge[frozenset((a, b))] if x != i)
            if o in done: continue
            g = F[o]
            if any(g[n] == a and g[(n + 1) % 3] == b for n in range(3)): F[o] = g[::-1]
            done.add(o); todo.append(o)
    return np.array(F)
def flip(v, s): return np.asarray(v) * [1, 1, s]
def build():
    M = Mesh()
    v, f, _ = loft([sec([0, 0, z], [0, 0, 1], w, d, 8) for z, w, d in ((-.064, .033, .044), (0, .037, .048), (.064, .033, .044))], (False, False)); M.add(v, f, 'wrap', 'Bow', 'Grip')
    for s, u, end in ((1, 'Upper', 'Top'), (-1, 'Lower', 'Bottom')):
        j1, j2, tip, wheel = (JX[x] for x in ('Bow' + u, f'Bow{u}2', f'Bow{u}Tip', 'Wheel' + end))
        v, f, _ = loft([sec([0, .002, z], [0, 0, 1], w, d, 8, 2.4) for z, w, d in ((.057, .046, .058), (.061, .066, .084), (.076, .066, .084), (.086, .054, .070))]); M.add(flip(v, s), f, 'brass', 'Bow', 'Ring')
        # riser: a beam with bevelled edges, three round holes (eight-sided) right through
        A, B = np.array([.004, .080]), np.array([-.068, .262]); ax = (B - A) / np.linalg.norm(B - A); nr = np.array([ax[1], -ax[0]]); L = np.linalg.norm(B - A); al = [0, .022, .072, .122, .172, L]; V, F = [], []; at = lambda x, l, q: [x, *(A + ax * l + nr * q)]; add_ = lambda x, l, q: (V.append(at(x, l, q)), len(V) - 1)[1]; X0, X1, Q0, Q1 = .0255, .0190, .0275, .0360
        G = {(i, k, sd): add_(sd * X0, l, k * Q0) for i, l in enumerate(al) for k in (-1, 1) for sd in (-1, 1)}; E_ = {(i, k, sd): add_(sd * X1, al[i], k * Q1) for i in (0, 5) for k in (-1, 1) for sd in (-1, 1)}
        for sd in (-1, 1):
            for i in (0, 4): a, b, c, d = G[i, -1, sd], G[i + 1, -1, sd], G[i + 1, 1, sd], G[i, 1, sd]; F += [(a, b, c), (a, c, d)][::1] if sd > 0 else [(a, c, b), (a, d, c)]
            for k in (-1, 1):                              # bevel: a fan from its two outer corners to the stations
                o0, o1 = E_[0, k, sd], E_[5, k, sd]; t_ = [(o0, G[i, k, sd], G[i + 1, k, sd]) for i in range(3)] + [(o0, G[3, k, sd], o1)] + [(o1, G[i, k, sd], G[i + 1, k, sd]) for i in (3, 4)]; F += [x if k * sd < 0 else x[::-1] for x in t_]
        rh = .0175; HO = {}
        for i in (1, 2, 3):
            lc = (al[i] + al[i + 1]) / 2
            for sd in (-1, 1):
                HO[i, sd] = h = [add_(sd * X0, lc + rh * np.cos(q), rh * np.sin(q)) for q in (np.arange(8) + .5) * np.pi / 4]; c = [G[i + 1, 1, sd], G[i, 1, sd], G[i, -1, sd], G[i + 1, -1, sd]]          # corners at 45, 135, 225, 315 degrees
                for n_ in range(4): a, b = h[2 * n_], h[2 * n_ + 1]; e = h[(2 * n_ + 2) % 8]; t_ = [(c[n_], b, a), (c[n_], e, b), (c[n_], c[(n_ + 1) % 4], e)]; F += [x[::-1] if sd < 0 else x for x in t_]
            a, b = HO[i, 1], HO[i, -1]; F += [q for n_ in range(8) for q in ((a[n_], a[(n_ + 1) % 8], b[(n_ + 1) % 8]), (a[n_], b[(n_ + 1) % 8], b[n_]))]
        for k in (-1, 1): a, b, c, d = E_[0, k, -1], E_[5, k, -1], E_[5, k, 1], E_[0, k, 1]; F += [(a, b, c), (a, c, d)] if k > 0 else [(a, c, b), (a, d, c)]
        for e in (0, 5): pol = [E_[e, 1, -1], E_[e, 1, 1], G[e, 1, 1], G[e, -1, 1], E_[e, -1, 1], E_[e, -1, -1], G[e, -1, -1], G[e, 1, -1]]; t_ = [(pol[0], pol[n_], pol[n_ + 1]) for n_ in range(1, 7)]; F += t_ if e else [x[::-1] for x in t_]
        F = outward(np.array(V), np.array(F)); M.add(flip(V, s), F, 'redwood', 'Bow', 'Riser')
        # steel plate on the outside of the joint, its edges cut like a herring bone
        C0, C1 = np.array([-.108, .205]), np.array([-.044, .372]); ax = (C1 - C0) / np.linalg.norm(C1 - C0); nr = np.array([ax[1], -ax[0]]) * -1; L = np.linalg.norm(C1 - C0); st = [(0, .024), (.014, .041), (.050, .048), (.053, .039), (.088, .048), (.091, .039), (.126, .048), (.129, .039), (L, .045)]; R = []
        for l, w in st: c = C0 + ax * l; b = .017 * (1 if .03 < l < .15 else .75); R.append(np.array([[-w, *(c - nr * .006)], [-w * .45, *(c + nr * b)], [w * .45, *(c + nr * b)], [w, *(c - nr * .006)], [w * .6, *(c - nr * .018)], [-w * .6, *(c - nr * .018)]]))
        v, f, _ = loft(R); M.add(flip(v, s), f, 'plate', 'Bow', 'Plate')
        for x in (-.024, .024):                            # two brass claws, forwards and away from the limb
            p = np.array([[x, -.098, .222], [x * 1.05, -.112, .194], [x * 1.12, -.139, .168], [x * 1.18, -.172, .157], [x * 1.2, -.205, .160]]); v, f, _ = path(p, [.0135, .0135, .0110, .0080, 0], 4); M.add(flip(v, s), f, 'brass', 'Bow', 'Claw')
        # double limb
        q = np.linspace(0, 1, 8); share = np.clip((q - .06) / .94, 0, 1); wq = np.zeros((len(q), len(JN))); wq[:, 0] = np.clip(1 - 2 * share, 0, 1); wq[:, j2] = np.clip(2 * share - 1, 0, 1); wq[:, j1] = 1 - wq[:, 0] - wq[:, j2]
        for x in (-SIDE, SIDE):
            R = [sec([x * (.70 + .30 * min(a / .2, 1)), *ROD(a)], [0, *ROD(a, 1)], .024 - .003 * a, .031 - .008 * a, 6, 2.6, 0) for a in q]; v, f, _ = loft(R, (False, False)); M.add(flip(v, s), f, 'limb', np.repeat(wq, 6, 0), 'Limb')
            # brass shoe on the rod's end, runs over the axle and out into the hook
            sx = np.sign(x); e, w = ROD(1.), WHEEL[1:]; c = [(e - ROD(1., 1) / np.linalg.norm(ROD(1., 1)) * .020), e + (w - e) * .35, w, w + np.array([.020, .034]), w + np.array([.050, .044]), w + np.array([.078, .032]), w + np.array([.088, .006])]; p = np.array([[x + sx * o, *y] for o, y in zip((0, -.001, -.004, -.004, -.004, -.004, -.004), c)]); v, f, _ = path(p, [.0165, .0150, .0125, .0105, .0095, .0072, 0], 5); M.add(flip(v, s), f, 'brass', f'Bow{u}Tip', 'Shoe')
        # wheel: two brass flanges with the string's groove between them, a steel disc with three spokes
        n = 18; pr = [(.0125, .036), (.0135, RW + .001), (.004, RS - .001)]; a = (np.arange(n) + .5) * 2 * np.pi / n; ring = lambda x, r: np.c_[np.full(n, x), WHEEL[1] + r * np.cos(a), WHEEL[2] + r * np.sin(a)]; R = [ring(-x, r) for x, r in pr] + [ring(x, r) for x, r in pr[::-1]]; v, f, b = loft(R, (False, False)); f = list(f); m = ['brass'] * len(f)
        for sd, o in ((-1, 0), (1, 5 * n)):
            v = np.concatenate([v, [[sd * .007, WHEEL[1], WHEEL[2]]]]); c = len(v) - 1
            for k in range(n): t = (o + k, o + (k + 1) % n, c); f.append(t if sd > 0 else t[::-1]); m.append('steel' if k % 6 < 3 else 'steeldark')
        M.add(flip(v, s), f, m, 'Wheel' + end, 'Wheel')
        v, f, _ = loft([np.c_[np.full(6, x), WHEEL[1] + r * np.cos(np.arange(6) * np.pi / 3), WHEEL[2] + r * np.sin(np.arange(6) * np.pi / 3)] for x, r in ((-.040, .007), (-.036, .011), (.036, .011), (.040, .007))]); M.add(flip(v, s), f, 'brass', f'Bow{u}Tip', 'Axle')
    # two strings: each leaves one wheel on the archer's side and the other wheel on the far side, so they cross
    r = RS
    for x, k in ((-.0062, 1), (.0062, -1)):
        T, B = WHEEL + [x, k * r, 0], WHEEL * [1, 1, -1] + [x, -k * r, 0]; T[0] = B[0] = x * .35; c = T + (B - T) * ((T[2] - NOCKZ) / (T[2] - B[2])); c[1] = .179 + (c[1] - .179) * .92; c[0] = x; P_ = [T, c + (T - c) * .013, c, c + (B - c) * .011, B]; W = np.zeros((5, len(JN))); W[0, JX['StringTop']] = W[4, JX['StringBottom']] = 1; W[1:4, JX['Nock']] = 1; f1 = lambda z: 1
        for i, (o, h) in ((1, ('StringTop', .013)), (3, ('StringBottom', .011))): W[i] = 0; W[i, JX['Nock']] = 1 - h; W[i, JX[o]] = h
        v, f, _ = path(P_, [.0062, .0066, .0070, .0066, .0062], 4); M.add(v, f, 'string', np.repeat(W, 4, 0), 'String')
    # spare arrows in front of the lower limb, points in the dish; the sixth place belongs to the arrow he takes (joint Arrow)
    for i, (a, b) in enumerate(SLOT):
        if i == TAKE: continue
        v, f, m = arrow(np.linalg.norm(b - a), CL, small=True); wq = np.zeros((len(v), len(JN))); h = np.clip((v[:, 2] - CL * 1.2) / (v[:, 2].max() - CL * 1.2), 0, 1); wq[:, JX['BowLowerTip']] = h; wq[:, 0] = 1 - h; M.add(place(v, a, b), f, m, wq, 'Spare')
    # dish
    c0 = DISH; ax = np.array([0, *(-(ROD(.8) - ROD(.4)))]) * [1, 1, -1]; ax = np.array([0, -(ROD(.8) - ROD(.4))[0], (ROD(.8) - ROD(.4))[1]]); ax /= np.linalg.norm(ax); yy = np.cross(ax, [1, 0, 0]); n = 12; a = (np.arange(n) + .5) * 2 * np.pi / n; rg = lambda h, k: c0 + ax * h + np.outer(np.cos(a) * .096 * k, [1, 0, 0]) + np.outer(np.sin(a) * .043 * k, yy); v, f, b = loft([rg(-.030, .34), rg(-.018, .78), rg(.012, 1.), rg(.008, .90), rg(-.012, .55)]); wq = np.zeros((len(v), len(JN))); wq[:, JX['BowLowerTip']] = 1; M.add(v, f, ['steel' if x in (0, 1, -1, 2) else 'steeldark' for x in b], wq, 'Dish')
    v, f, _ = path([c0 - ax * .012 + yy * .01, (c0 - ax * .012 + WHEEL * [1, 1, -1]) / 2, WHEEL * [1, 1, -1] + [0, -.030, .0]], [.012, .010, .008], 4); M.add(v, f, 'steeldark', 'BowLowerTip', 'Dish')
    return M
def arrow(L, fl, small=False):
    """Along z, nock end at 0, point at L. The clipped ones have no point (it stands in the dish)."""
    V, F, M = [], [], []; k = 3 if small else 5; c = lambda r, z: np.c_[r * np.cos(np.arange(k) * 2 * np.pi / k), r * np.sin(np.arange(k) * 2 * np.pi / k), np.full(k, z)]
    def put(v, f, m): b = len(V); V.extend(np.asarray(v).tolist()); F.extend((np.asarray(f) + b).tolist()); M.extend([m] * len(f) if isinstance(m, str) else m)
    v, f, b = loft([c(.0054, 0), c(.0050, .02), c(.0044, L - (.0 if small else .05))], (True, not small)); put(v, f, 'shaft')
    for i in range(3):                                     # broad pale vanes, each a closed thin wedge
        a = np.pi / 2 + i * 2 * np.pi / 3; r, t = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]); pr = [(.002, .012), (.027, .004), (.027, .086), (.002, .112)]; v = [r * x + t * sd * (.0022 if x < .01 else .0008) + [0, 0, z] for sd in (1, -1) for x, z in pr]; f = [(0, 1, 2), (0, 2, 3), (6, 5, 4), (7, 6, 4)] + ([] if small else [q for x in range(1, 3) for q in ((x + 1, x, 4 + x), (x + 1, 4 + x, 5 + x))] + [(1, 0, 4), (1, 4, 5)]); put(v, f, 'feather')
    if not small:
        h = [(0, 0, L), (.020, 0, L - .066), (.0055, 0, L - .056), (0, .0075, L - .05), (-.0055, 0, L - .056), (-.020, 0, L - .066), (0, -.0075, L - .05)]; put(h, [(0, 1, 3), (1, 2, 3), (0, 3, 5), (5, 3, 4), (0, 6, 1), (1, 6, 2), (0, 5, 6), (5, 4, 6), (2, 4, 3), (4, 2, 6)], 'point')
    return np.array(V), np.array(F), M
def place(v, a, b):
    z = (b - a) / np.linalg.norm(b - a); x = np.array([1., 0, 0]); x -= (x @ z) * z; x /= np.linalg.norm(x); return a + v @ np.array([x, np.cross(z, x), z])
LEN, CL = .772, .095; low = lambda a: np.array([0, ROD(a)[0], -ROD(a)[1]])
DISH = np.array([0, .080, -.716]); SLOT = []; TAKE = 0
for x, d in ((-.083, .010), (-.050, .030), (-.017, .042), (.017, .042), (.050, .030), (.083, .010)):       # from his right to his left; d: how far in front of the limb
    ax = low(.85) - low(.1); ax /= np.linalg.norm(ax); fr = np.array([0, ax[2], -ax[1]]) * 1; fr = fr if fr[1] < 0 else -fr; SLOT.append((low(-.33 if 0 else 0) * 0 + np.array([x, 0, 0]) + low(0) + fr * (.026 + d) - ax * .070, np.array([x * .82, 0, 0]) + DISH - ax * .012 + fr * (.35 * d)))
def rotx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def local():                                               # rest offsets to the parent joint
    return np.array([JP[i] - JP[PAR[i]] if PAR[i] >= 0 else JP[i] for i in range(len(JN))])
TURN = np.radians(72)                                       # each wheel has paid out this much string at full draw; the limbs bend as far as the string's length asks for
def tangents(c, k, s, n):                                  # length of the free string from wheel centre c to the nock, on side k
    d = np.linalg.norm(n - c); return np.sqrt(max(d * d - RS ** 2, 1e-9))
def pose(nock=None, bow=np.eye(3), org=np.zeros(3), flex=None):
    """nock: string point in the bow's frame, None = at rest. Returns R (13,3,3), p (13,3) in the world and the wheels' turn in degrees. The arrow lies in its clip."""
    rest = JP[JX['Nock']]; nk = rest if nock is None else np.asarray(nock, float); d = max(0., nk[1] - rest[1]) if flex is None else 0; R = np.zeros((len(JN), 3, 3)); p = np.zeros((len(JN), 3)); R[:] = np.eye(3); LO = local(); turn = []
    for u, s, end in (('Upper', 1, 'Top'), ('Lower', -1, 'Bottom')):
        a1, a2, t = JX['Bow' + u], JX[f'Bow{u}2'], JX[f'Bow{u}Tip']; c0 = JP[t]; b = lambda q, o: np.arctan2((q - o)[1], -s * (q - o)[2])
        def bend(a):
            R[a1] = rotx(-s * a * .5); p[a1] = LO[a1]; R[a2] = rotx(-s * a); p[a2] = p[a1] + R[a1] @ LO[a2]; R[t] = R[a2]; p[t] = p[a2] + R[a2] @ LO[t]; da = b(nk, p[t]) - b(rest, c0)
            return (tangents(p[t], 1, s, nk) - tangents(c0, 1, s, rest)) / RS + max(da, 0), da
        want = TURN * d / (DRAW - rest[1]); fn = lambda x: bend(x)[0] - want; a = (flex or 0.) if d <= 1e-6 or flex is not None else brentq(fn, -.1, 1.) if fn(-.1) * fn(1.) < 0 else min((-.1, 1.), key=lambda x: abs(fn(x))); th, da = bend(a); w, g = JX['Wheel' + end], JX['String' + end]
        R[g] = rotx(s * da); p[g] = p[w] = p[t]; R[w] = R[t] @ rotx(-s * th); turn.append((np.degrees(th), np.degrees(a)))
    p[JX['Nock']] = nk; z = SLOT[TAKE][1] - SLOT[TAKE][0]; L = np.linalg.norm(z); z /= L; x = np.array([1., 0, 0]); x -= (x @ z) * z; x /= np.linalg.norm(x); R[JX['Arrow']] = np.stack([x, np.cross(z, x), z], 1); p[JX['Arrow']] = SLOT[TAKE][0]
    return bow @ R, p @ bow.T + org, turn
if __name__ == '__main__':
    M = build(); v, f, m, w = np.array(M.v), np.array(M.f), np.array(M.m), np.array(M.w); av, af, am = arrow(LEN, CL); L0 = np.linalg.norm(SLOT[TAKE][1] - SLOT[TAKE][0]); n0 = len(v)
    # the arrow he takes: stored full length at its own joint; in the clip it is drawn shorter by the joint's scale (CLIP)
    R, p, _ = pose(); A = JX['Arrow']; av = av @ np.eye(3); v = np.concatenate([v, av + JP[A]]); f = np.concatenate([f, af + n0]); m = np.concatenate([m, [MATS.index(x) for x in am]]); wa = np.zeros((len(av), len(JN))); wa[:, A] = 1; w = np.concatenate([w, wa]); part = np.array(M.part + ['Arrow'] * len(af))
    np.savez(P / 'work/bow.npz', v=v, f=f, m=m, mats=MATS, w=w, jn=JN, jp=JP, par=PAR, part=part, clip=L0 / LEN)
    print(len(v), 'vertices', len(f), 'triangles', {k: int((part == k).sum()) for k in dict.fromkeys(part)}); print('size', (v.max(0) - v.min(0)).round(3), 'clipped arrow', round(L0, 3), 'of', LEN)
    for d in (.179, .3, .45, DRAW): R, p, t = pose([0, d, NOCKZ]); print(f'nock {d:.3f}: tips apart {np.linalg.norm(p[JX["BowUpperTip"]] - p[JX["BowLowerTip"]]):.3f} m, tip back {p[JX["BowUpperTip"]][1] - .179:+.3f}, wheel turn and limb bend, degrees: upper {t[0][0]:.0f} {t[0][1]:.1f}, lower {t[1][0]:.0f} {t[1][1]:.1f}')
