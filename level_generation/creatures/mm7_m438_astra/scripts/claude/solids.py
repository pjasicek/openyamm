"""Claude round, step 3: bones, rope belt with knot and tails, headband with knot, ribs. Every form is one function sampled twice: finely for the bake, coarsely for the game mesh.
Returns {name: dict(hi=(v,f,mat), lo=(v,f,mat), w=function(points)->dense weights)}; bind space, mm. mat: 0 flesh 1 tendon 2 clot 3 skin 4 bone 5 cloth 6 cord 7 marrow."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
from bvh import Tree
TAU = 2 * np.pi
def bind_arm(v, s=-1):
    a = np.radians(-s * 29); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); c = np.array([174 * s, 0, 1423]); return (v - c) @ R.T + c
def loft(rows, cyclic=False):
    """rows: m rings of n points. Closed skin, caps as fans from the first corner of each end."""
    a = np.asarray(rows, float); m, n, _ = a.shape; ix = lambda j, i: (j % m) * n + i % n; f = []
    for j in range(m if cyclic else m - 1):
        for i in range(n): f += [(ix(j, i), ix(j, i + 1), ix(j + 1, i + 1)), (ix(j, i), ix(j + 1, i + 1), ix(j + 1, i))]
    if not cyclic: f += [(ix(0, 0), ix(0, i + 1), ix(0, i)) for i in range(1, n - 1)] + [(ix(m - 1, 0), ix(m - 1, i), ix(m - 1, i + 1)) for i in range(1, n - 1)]
    v = a.reshape(-1, 3); f = np.array(f); return v, f if np.einsum('ij,ij->', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])) > 0 else f[:, ::-1]
def cat(l): o = 0; V, F, K = [], [], []; [(V.append(v), K.append(np.broadcast_to(k, len(v))), F.append(f)) for v, f, k in l]; return np.vstack(V), np.vstack([f + sum(len(x) for x in V[:i]) for i, f in enumerate(F)]), np.concatenate(K)
def spline(keys, t):
    from scipy.interpolate import PchipInterpolator, CubicSpline
    k = np.asarray(keys, float); u = np.linspace(0, 1, len(k)) if len(k) < 3 else np.r_[0, np.cumsum(np.linalg.norm(np.diff(k[:, :3], axis=0), axis=1))]; u = u / u[-1]; return PchipInterpolator(u, k)(t)
def frames(p, ref):
    d = unit(np.gradient(p, axis=0)); X = []; r = np.asarray(ref, float)
    for q in d: r = unit(r - q * (q @ r)); X.append(r)
    X = np.array(X); return d, X, np.cross(d, X)
def shaft(keys, t, n, prof, ref=(1, 0, 0), relief=None, tip=None, base=None):
    k = spline(keys, t); p = k[:, :3]; d, X, Y = frames(p, ref); th = np.arange(n) * TAU / n; rows = []
    for j in range(len(t)):
        r = k[j, 3] * prof(th, t[j]); q = p[j] + r[:, None] * (np.cos(th)[:, None] * X[j] + np.sin(th)[:, None] * Y[j])
        if tip is not None: q = q + d[j] * (tip(th) * ss(tip.start, 1, t[j]))[:, None]
        rows.append(q)
    rows = np.array(rows)
    if relief is not None: c = np.repeat(p[:, None], n, 1); rows += unit(rows - c) * relief(rows.reshape(-1, 3), np.repeat(t, n), np.tile(th, len(t))).reshape(len(t), n, 1)
    return rows
def bone_relief(ax, amp=1., seed=3):
    fr = np.full(3, 1 / 3.2); fr[ax] = 1 / 45.; fc = np.full(3, 1 / 9.); fc[ax] = 1 / 120.
    return lambda q, t, th: amp * (.45 * noise(q, fr, seed, 2) - 1.5 * bell(noise(q, fc, seed + 1, 2), .1, .05) + .8 * noise(q, 1 / 16, seed + 2, 2) - .9 * ss(.35, .7, noise(q, 1 / 5, seed + 4, 2)))
class Tip:
    """Broken end: an oblique break with a few splinter points."""
    def __init__(s, start, a, seed): r = np.random.default_rng(seed); s.start = start; s.a = a; s.k = r.uniform(0, TAU, 4)
    def __call__(s, th): return s.a * (.75 * np.cos(th - s.k[0]) + .42 * np.abs(np.cos(1.5 * th - s.k[1])) ** 3 * 1.6 + .30 * np.sin(5 * th + s.k[2]) - .2)
def broken_bone(keys, seed, ax, start=.80, a=9, hollow=.62, N=(110, 40), M=(4, 6), ref=(1, 0, 0), amp=.8, slant=0):
    """A shaft broken off at a slant: an oblique, splintered face with a shallow, filled marrow, no round black hole (from the front two holes read as a pair of eyes)."""
    r = np.random.default_rng(seed); ph = r.uniform(0, TAU, 3); prof = lambda th, t: 1 + .10 * np.cos(2 * th + 1) + .05 * np.cos(3 * th); tip = lambda th: a * (1.0 * np.cos(th - slant) + .28 * np.abs(np.sin(1.5 * th + ph[0])) + .16 * np.sin(4 * th + ph[1])); out = []
    class Tp:
        def __init__(s): s.start = start
        def __call__(s, th): return tip(th)
    for n, t, rel in ((N[1], np.linspace(0, 1, N[0]), bone_relief(ax, amp, seed)), (M[1], np.linspace(0, 1, M[0]), None)):
        o = shaft(keys, t, n, prof, ref, rel, Tp()); c = o[-1].mean(0); x_ = unit(o[-1].mean(0) - o[-2].mean(0)); inn = c + (o[-1] - c) * hollow - x_ * 1.2
        if rel is not None: bot = c + (o[-1] - c) * hollow * .6 - x_ * 3.2; v, f = loft(np.vstack([o, inn[None], bot[None]])); m = np.full(len(v), 4); m[-2 * n:] = 7; m[-2 * n:-n] = 4
        else: v, f = loft(o); m = np.full(len(v), 4)
        out.append((v, f, m))
    return out
L = lambda pts: [(-88 - a, b, c, r) for a, b, c, r in pts]
def shins():
    tib = L([(-4, -4, 500, 30), (-4, -11, 462, 24), (-4, -16, 420, 15.5), (-4, -18, 385, 12.8), (-5, -18, 352, 11.6), (-3, -17, 322, 13.2), (-4, -16, 292, 11.0), (-6, -15, 262, 12.4), (-5, -14, 232, 10.8), (-7, -10, 185, 12), (-8, -5, 130, 14), (-8, -2, 98, 14), (-8, 0, 74, 10)])
    fib = L([(24, 6, 470, 13), (24, 5, 440, 9), (23, 2, 380, 7.2), (24, 1, 345, 6.0), (21, 0, 312, 7.6), (22, -1, 280, 6.0), (20, -1, 245, 7.0), (21, 0, 185, 7), (22, 2, 130, 9.5), (23, 3, 98, 12), (23, 3, 74, 8)])
    pt = lambda th, t: 1 + .06 * np.cos(3 * (th - 3 * np.pi / 2)) * ss(1.0, .6, t) * ss(0, .3, t) + .05 * np.cos(2 * th); pf = lambda th, t: 1 + .10 * np.cos(2 * th + .6); H = []; Lo = []
    for keys, pr, sd, lt in ((tib, pt, 3, [.06, .17, .30, .37, .44, .52, .60, .70, .97]), (fib, pf, 8, [.08, .30, .42, .52, .70, .97])):
        v, f = loft(shaft(keys, np.linspace(0, 1, 260), 64, pr, (1, 0, 0), bone_relief(2, .9, sd))); H.append((v, f, 4)); v, f = loft(shaft(keys, np.array(lt), 8 if sd == 3 else 5, pr)); Lo.append((v, f, 4))
    return dict(hi=cat(H), lo=cat(Lo), w=lambda v: dense({'R_Calf': np.ones(len(v))}, len(v)))
def fore_share(v): return .45 * ss(ARM_L - 75, ARM_L + 35, arm_axis(v)[0])
def stump_w(v):
    """Skin, flesh and bones of the torn end follow one rule along the arm, so no gap opens between them when the elbow that is gone would bend."""
    f = fore_share(v); return dense({'R_Forearm': f, 'R_UpperArm': 1 - f}, len(v))
def stump_bones():
    """Two long, thin bones out of the torn upper arm, one a little shorter, spread like the sprite's."""
    A = lambda pts: [(-173 + a, -2 + b, c, r) for a, b, c, r in pts]; H = []; Lo = []
    for keys, sd, a, sl in ((A([(-3, -9, 1106, 8), (-4, -11, 1060, 7.4), (-6, -14, 1020, 6.8), (-9, -18, 978, 6.2)]), 5, 7, .8), (A([(4, 9, 1106, 7), (5, 11, 1064, 6.4), (5, 14, 1030, 5.8), (4, 17, 998, 5.2)]), 12, 6, 2.4)):
        h, l = broken_bone(keys, sd, 2, .80, a, slant=sl); H.append((bind_arm(h[0]), h[1], h[2])); Lo.append((bind_arm(l[0]), l[1], l[2]))
    return dict(hi=cat(H), lo=cat(Lo), w=stump_w)
def elbow_bones():
    """Broken end of the club: a long splinter off the middle and a thin short one, different in length, thickness and break."""
    E = lambda pts: [(a, c, b, r) for a, b, c, r in pts]; H = []; Lo = []
    for keys, sd, a, sl in ((E([(12, 12, -214, 11), (13, 13, -262, 9.5), (15, 15, -300, 8.6), (18, 18, -332, 7.4)]), 17, 15, 1.2), (E([(-14, -8, -214, 8), (-16, -10, -248, 7), (-18, -13, -272, 6.2), (-20, -16, -290, 5.4)]), 25, 8, 3.6)):
        h, l = broken_bone(keys, sd, 1, .72, a, ref=(1, 0, 0), slant=sl); H.append(h); Lo.append(l)
    return dict(hi=cat(H), lo=cat(Lo), w=None)
def trunk_w(v):
    z = v[:, 2]; k = [978, 1060, 1170, 1290, 1440, 1490, 1532]; n = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Spine2', 'Neck', 'Head']; w = np.zeros((len(v), len(NAMES)))
    for i, q in enumerate(n): e = np.zeros(7); e[i] = 1; w[:, NAMES.index(q)] += np.interp(z, k, e)
    return w
_fl = {}
def flank(T, z, side=1):
    """Radius of the trunk's skin seen from an upright axis inside the flank, at the angle T (0 = straight out, + = front). side 1: his whole left flank mirrored, the outline the torn one has to keep; -1: the torn right one."""
    if side not in _fl:
        d = np.load(W / 'astra/skin_high.npz'); v = warp(d['v'] * 1000, 'body') * [side, 1, 1]; c = v[d['f']].mean(1); _fl[side] = Tree(v, d['f'][(c[:, 0] > 0) & (c[:, 0] < 158) & (c[:, 2] > 980) & (c[:, 2] < 1400)].astype(int)[:, ::side])
    T, z = np.broadcast_arrays(np.asarray(T, float), np.asarray(z, float)); sh = T.shape; T, z = T.ravel(), z.ravel(); dr = np.c_[np.cos(T), -np.sin(T), 0 * T]; o = np.c_[FAX[0] + 260 * dr[:, 0], FAX[1] + 260 * dr[:, 1], z]; h = _fl[side].ray(o, -dr, 300.)[0]; return (260 - np.where(np.isfinite(h), h, 250)).reshape(sh)
FAX = (35., 4.)
def flank_xyz(T, z, r): return np.stack([-(FAX[0] + r * np.cos(T)), FAX[1] - r * np.sin(T), z], -1)
def smooth_flank(T, z):
    """The mirrored flank without its small relief: grid once, smoothed."""
    from scipy.ndimage import gaussian_filter, map_coordinates
    if 'g' not in _fl: a = np.linspace(-1.7, 1.7, 171); b = np.linspace(1000, 1380, 191); _fl['g'] = gaussian_filter(np.maximum(flank(*np.meshgrid(a, b)), 55), (4, 3), mode='nearest')
    return map_coordinates(_fl['g'], [(np.asarray(z, float).ravel() - 1000) / 2, (np.asarray(T, float).ravel() + 1.7) / .02], order=1, mode='nearest').reshape(np.broadcast(T, z).shape)
def hole_span(T, z, need=7.):
    """First and last angle of a course at which the skin of the torn side is missing."""
    k = oval(T, z) < 1; k &= np.abs(T) < 1.3; i = np.flatnonzero(k); return (T[i[0]], T[i[-1]]) if len(i) else (0., 0.)
RIBZ = [1229, 1199, 1161, 1134, 1101]; RIBW = [4.7, 5.5, 4.3, 5.2, 3.8]
def oval(T, z): return np.hypot((T + .08) / 1.02, (z - 1157 - 26 * T) / 86)
def polar(v): return -np.arctan2(v[:, 1] - FAX[1], -(v[:, 0] + FAX[0])), np.hypot(v[:, 1] - FAX[1], v[:, 0] + FAX[0])
def on_flank(v, T, r): k = (np.abs(T) < 1.55) & (v[:, 2] > 1026) & (v[:, 2] < 1372) & (v[:, 0] < -FAX[0]); k[k] = r[k] < smooth_flank(T[k], v[k, 2]) + 30; return k
GT = np.linspace(-1.56, 1.56, 209); GZ = np.arange(1026, 1373, 1.5)
def flank_map(v, f):
    """Astra's crater reached the armpit and its torn edge folds over itself, so points cannot simply be pushed out. The place (D: too deep or folded, 9 mm wider) is found in angle and height, the radius over it is filled from its rim over the form of the whole flank."""
    from scipy.ndimage import binary_dilation, binary_fill_holes, label
    import scipy.sparse as sp; from scipy.sparse.linalg import spsolve
    T, r = polar(v); k = on_flank(v, T, r); n = vnormals(v, f); c = (n * unit(np.c_[v[:, 0] + FAX[0], v[:, 1] - FAX[1], 0 * r])).sum(1); K = np.flatnonzero(k); sf = smooth_flank(T[K], v[K, 2]); a = np.round((T[K] - GT[0]) / (GT[1] - GT[0])).astype(int); b = np.round((v[K, 2] - GZ[0]) / 1.5).astype(int); ok = (a >= 0) & (a < len(GT)) & (b >= 0) & (b < len(GZ)); K, sf, a, b = K[ok], sf[ok], a[ok], b[ok]
    bad = (r[K] < sf - 6) | ((c[K] < .25) & (r[K] < sf + 5)); D = np.zeros((len(GZ), len(GT)), bool); D[b[bad], a[bad]] = True; lb, _ = label(binary_dilation(D, iterations=2)); core = lb == np.bincount(lb[lb > 0]).argmax(); D = binary_fill_holes(binary_dilation(core, iterations=5)); D |= oval(*np.meshgrid(GT, GZ)) < 1.35
    s_ = np.zeros(D.shape); m_ = np.zeros(D.shape); g = ~D[b, a]; np.add.at(s_, (b[g], a[g]), r[K][g] - sf[g]); np.add.at(m_, (b[g], a[g]), 1); known = m_ > 0; R = np.where(known, s_ / np.maximum(m_, 1), 0.); N_ = D.size; idx = np.arange(N_).reshape(D.shape); A = sp.lil_matrix((N_, N_)).tocsr()
    for p, q in ((idx[1:].ravel(), idx[:-1].ravel()), (idx[:, 1:].ravel(), idx[:, :-1].ravel())): A = A + sp.coo_matrix((np.ones(2 * len(p)), (np.r_[p, q], np.r_[q, p])), (N_, N_)).tocsr()
    L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; kn = known.ravel().astype(float); R = spsolve((sp.diags(1 - kn) @ L + sp.diags(kn)).tocsc(), R.ravel() * kn).reshape(D.shape); R += smooth_flank(*np.meshgrid(GT, GZ)); np.savez(N / 'flank_map.npz', R=R, D=D); _fl['m'] = (R, D); print('flank map: open place', D.sum(), 'cells, filled', (~known).sum(), 'radius', R[D].min().round(1), R[D].max().round(1))
def fmap(T, z, what=0):
    from scipy.ndimage import map_coordinates
    if 'm' not in _fl: q = np.load(N / 'flank_map.npz'); _fl['m'] = (q['R'], q['D'])
    return map_coordinates(_fl['m'][what].astype(float), [(np.asarray(z, float) - GZ[0]) / 1.5, (np.asarray(T, float) - GT[0]) / (GT[1] - GT[0])], order=1, mode='nearest')
def turn_in(T, z, deep=0.):
    """value of the oval wound (< 1 = open) and how far the skin draws in there"""
    q = flank_xyz(T, z, smooth_flank(T, z)); e = oval(T, z) + .13 * noise(q, 1 / 23, 620, 2) + .05 * noise(q, 1 / 8, 621, 2); return e, 12.5 * ss(1.24, 1.0, e) + deep * ss(1., .86, e)
def cover(v, deep=0.):
    """The flank wound after the sprite: an oval in the lower half, its torn edge turned in 12 mm. Works on skin already repaired by repatch() or fine_patch()."""
    v = np.array(v, float); T, r = polar(v); k = np.flatnonzero(on_flank(v, T, r)); e = np.full(len(v), 9.); e[k], d = turn_in(T[k], v[k, 2], deep); f = 1 - d / np.maximum(r[k], 1); v[k, 0] = -FAX[0] + (v[k, 0] + FAX[0]) * f; v[k, 1] = FAX[1] + (v[k, 1] - FAX[1]) * f; return v, e
def fine_patch(v, f, relief, deep):
    """detailed skin: the crater's triangles go, a fine sheet over the filled radius comes, with the same relief; returns v, f, oval value of all points, which are new"""
    T, r = polar(v); k = on_flank(v, T, r); ins = np.zeros(len(v), bool); ins[k] = fmap(T[k], v[k, 2], 1) > .5; ins |= (np.abs(T) < 1.5) & (v[:, 2] > 1040) & (v[:, 2] < 1340) & (v[:, 0] < -FAX[0]) & (r < 60) ; f = f[~ins[f].any(1)]
    a = np.linspace(-1.55, 1.55, 311); b = np.arange(1028, 1371, 1.); A, B_ = np.meshgrid(a, b); D = fmap(A.ravel(), B_.ravel(), 1).reshape(A.shape); on = D > .02; q = (on[1:, 1:] | on[:-1, 1:] | on[1:, :-1] | on[:-1, :-1]); i = np.arange(A.size).reshape(A.shape); g = np.vstack([np.c_[i[:-1, :-1][q], i[:-1, 1:][q], i[1:, 1:][q]], np.c_[i[:-1, :-1][q], i[1:, 1:][q], i[1:, :-1][q]]]); p = flank_xyz(A.ravel(), B_.ravel(), fmap(A.ravel(), B_.ravel())); g = g if (vnormals(p, g)[g[:, 0]] * unit((p + [FAX[0], -FAX[1], 0])[g[:, 0]] * [1, 1, 0])).sum(1).mean() > 0 else g[:, ::-1]
    u, g = np.unique(g, return_inverse=True); g = g.reshape(-1, 3); p = p[u]; p = p + unit((p + [FAX[0], -FAX[1], 0]) * [1, 1, 0]) * relief(p)[:, None]; w, e = cover(np.vstack([v, p]), deep); print('detailed skin: patch', len(p), 'points'); return w, np.vstack([f, g + len(v)]), e, np.r_[np.zeros(len(v), bool), np.ones(len(p), bool)]
def inside(p, poly):
    c = np.zeros(len(p), bool)
    for a, b in zip(poly, np.roll(poly, -1, 0)): k = (a[1] > p[:, 1]) != (b[1] > p[:, 1]); c[k] ^= p[k, 0] < (b[0] - a[0]) * (p[k, 1] - a[1]) / (b[1] - a[1]) + a[0]
    return c
def repatch(v, f, trunk, loops):
    """game mesh: the crater's triangles go, the hole is filled with new points on the filled radius, joined to the clean rim. Returns f, new points, (weights, rim ids) and the hole's number of triangles."""
    from scipy.spatial import Delaunay, cKDTree
    U = 88.; T, r = polar(v); k = on_flank(v, T, r) & trunk; w = np.zeros(len(v), bool); w[k] = fmap(T[k], v[k, 2], 1) > .5; w |= trunk & (np.abs(T) < 1.5) & (v[:, 2] > 1040) & (v[:, 2] < 1340) & (v[:, 0] < -FAX[0]) & (r < 60)
    c = v[f]; mid = np.concatenate([c, (c + np.roll(c, 1, 1)) / 2, c.mean(1, keepdims=True)], 1); Tm, rm = polar(mid.reshape(-1, 3)); kk = on_flank(mid.reshape(-1, 3), Tm, rm); h = np.zeros(len(kk), bool); h[kk] = fmap(Tm[kk], mid.reshape(-1, 3)[kk, 2], 1) > .5; drop = (w[f].any(1) | h.reshape(len(f), -1).any(1)) & trunk[f].all(1); g = f[~drop]
    for _ in range(6):                                                                                            # islands and pinched corners go too
        P2 = np.c_[T * U, v[:, 2]]; L = [l for l in loops(g) if on_flank(v[l], T[l], r[l]).mean() > .6]; l = max(L, key=lambda l: abs(np.dot(P2[l, 0], np.roll(P2[l, 1], 1)) - np.dot(P2[l, 1], np.roll(P2[l, 0], 1)))); rest = inside(P2, P2[l]) & on_flank(v, T, r) & trunk; rest[l] = False; x = rest[g].any(1)
        if not x.any(): break
        g = g[~x]
    poly = P2[l]; seg = np.linalg.norm(poly - np.roll(poly, -1, 0), axis=1); print('flank hole: rim', len(l), 'points, edges', seg.min().round(1), 'to', seg.max().round(1)); tr = cKDTree(np.vstack([poly + (np.roll(poly, -1, 0) - poly) * t for t in np.linspace(0, .9, 10)])); pts = []
    for rad, st in ((1.0, 9.), (1.13, 14.), (.80, 26.)):
        a = np.linspace(0, 2 * np.pi, 2000); tt = -.08 + 1.02 * rad * np.cos(a); zz = 1157 + 26 * tt + 86 * rad * np.sin(a); s = np.r_[0, np.cumsum(np.hypot(np.diff(tt) * U, np.diff(zz)))]; q = np.interp(np.arange(0, s[-1] - st / 2, st), s, a); tt = -.08 + 1.02 * rad * np.cos(q); zz = 1157 + 26 * tt + 86 * rad * np.sin(q)
        for _ in range(12): e = turn_in(tt, zz)[0]; e0 = oval(tt, zz); m = 1 + .7 * (rad - e) / np.maximum(e0, .3); tt = -.08 + (tt + .08) * m; zz = 1157 + 26 * tt + (zz - 1157 - 26 * tt) * m
        pts.append(np.c_[tt * U, zz])
    gx, gz = np.meshgrid(np.arange(-140, 141, 21.), np.arange(1030, 1372, 19.)); gx = gx + 10.5 * (np.arange(len(gz)) % 2)[:, None]; pts.append(np.c_[gx.ravel(), gz.ravel()]); keep = np.zeros((0, 2))
    for q, dm in zip(pts, (4., 7., 14., 13.)):
        q = q[inside(q, poly)]; q = q[tr.query(q)[0] > 6]; 
        if len(keep): q = q[cKDTree(keep).query(q)[0] > dm]
        keep = np.vstack([keep, q])
    nx = np.roll(poly, -1, 0); enc = (np.linalg.norm(keep[:, None] - (poly + nx) / 2, axis=2) < np.linalg.norm(nx - poly, axis=1) / 2 * 1.02).any(1); keep = keep[~enc]          # points inside an edge's circle would push the edge out of the triangulation
    allp = np.vstack([poly, keep]); t = Delaunay(allp).simplices; t = t[inside(allp[t].mean(1), poly)]; ed = {tuple(sorted(x)) for y in t for x in ((y[0], y[1]), (y[1], y[2]), (y[2], y[0]))}; miss = [i for i in range(len(l)) if tuple(sorted((i, (i + 1) % len(l)))) not in ed]; assert not miss, ('rim edges missing', miss)
    x = allp[t]; ar = (x[:, 1, 0] - x[:, 0, 0]) * (x[:, 2, 1] - x[:, 0, 1]) - (x[:, 1, 1] - x[:, 0, 1]) * (x[:, 2, 0] - x[:, 0, 0]); t[ar < 0] = t[ar < 0][:, ::-1]; t = t[np.abs(ar) > 1e-6]; Tn, zn = keep[:, 0] / U, keep[:, 1]; p = flank_xyz(Tn, zn, fmap(Tn, zn)); ids = np.r_[np.array(l), len(v) + np.arange(len(p))]; pv = np.vstack([v, p])
    d, i = cKDTree(poly).query(keep, 6); W_ = 1 / np.maximum(d, 1) ** 2; W_ /= W_.sum(1, keepdims=True); t = ids[t]
    e_ = {(a, b) for y in g for a, b in ((y[0], y[1]), (y[1], y[2]), (y[2], y[0]))}; flip = sum(((a, b) in e_) for y in t for a, b in ((y[0], y[1]), (y[1], y[2]), (y[2], y[0]))) > len(l) / 2; t = t[:, ::-1] if flip else t; print('flank patch:', len(p), 'points', len(t), 'triangles for', drop.sum()); return np.vstack([g, t]), p, W_, np.array(l)[i], d[:, 0]
def rib_z(i, T): return RIBZ[i] - 46 * T - 14 * T ** 2 + 2.5 * np.sin(3 * T + i)
def ribs():
    """Five thin ribs in the oval wound, uneven in thickness and distance, here and there under the flesh, the third one broken; the ends dive under the torn skin."""
    H = []; Lo = []
    seg = []
    for r in range(len(RIBZ)):
        T = np.linspace(-1.6, 1.6, 200); a, b = hole_span(T, rib_z(r, T)); print('rib', r, 'open from', round(a, 2), 'to', round(b, 2)); m_ = a + .56 * (b - a); seg += [(r, a, b, a - .2, b + .2)] if r != 2 else [(r, a, b, a - .2, m_ - .05), (r, a, b, m_ + .13, b + .2)]
    for r, a, b, t0, t1 in seg:
        pad = .20; T = np.linspace(t0, t1, 60); z = rib_z(r, T) - (5 * ss(t0 + .35, t0, T) if t0 > a else 0) + (4 * ss(t1 - .3, t1, T) if t1 < b else 0); dive = np.maximum(ss(a + .10, a - pad, T), ss(b - .10, b + pad, T)); R = smooth_flank(T, z) - 5 - 14 * dive - 7 * ss(.12, .55, noise(np.c_[T * 60, 0 * T + 37 * r, 0 * T], 1 / 26, 640, 1)); c = flank_xyz(T, z, R); w0 = RIBW[r]; k_ = 1 if t1 - t0 > .7 else .6
        for n, m, hi in ((28, 200, 1), (4, 8 if t1 - t0 > .9 else 5, 0)):
            t = np.linspace(0, 1, m); p = np.stack([np.interp(t, np.linspace(0, 1, 60), c[:, i]) for i in range(3)], 1); d = unit(np.gradient(p, axis=0)); up = np.tile([0, 0, 1.], (m, 1)); up = unit(up - d * (d * up).sum(1)[:, None]); out = np.cross(d, up); out *= np.sign((out * (p - [-FAX[0], FAX[1], 0]) * [1, 1, 0]).sum(1))[:, None]
            wd = w0 * (1 + .07 * np.sin(9 * t + r)) * np.interp(t, [0, .1, .9, 1], [.8, 1, 1, .8]) * (1 + .13 * np.sin(5 * t + 2 * r)) * (1 if hi else 1.12); th = np.arange(n) * TAU / n; rows = p[:, None] + wd[:, None, None] * np.cos(th)[None, :, None] * up[:, None] + (.80 if hi else .88) * w0 * np.sin(th)[None, :, None] * out[:, None]
            v, f = loft(rows)
            if hi: v = v + unit(v - np.repeat(p, n, 0)) * bone_relief(1, .7, 60 + r)(v, None, None)[:, None]
            (H if hi else Lo).append((v, f, 4))
    return dict(hi=cat(H), lo=cat(Lo), w=trunk_w)
def flankpad():
    """Red flesh between and behind the ribs: a sheet 11 mm under the outline of the whole flank, bulging a little between two ribs, that runs under the torn skin all round."""
    out = []
    for nt, nz, fine in ((260, 300, 1), (10, 10, 0)):
        T, z = np.meshgrid(np.linspace(-1.35, 1.35, nt), np.linspace(1048, 1336, nz)); r = smooth_flank(T, z) - 11.5
        if fine:
            q = flank_xyz(T, z, r).reshape(-1, 3); lay = np.min([np.abs(z - rib_z(i, T)) for i in range(len(RIBZ))], 0); r = r + 2.6 * ss(6, 15, lay) - 2.0 * ss(9, 4, lay) + (1.5 * np.abs(noise(q + [0, 0, 0], (1 / 5., 1 / 30, 1 / 3.4), 610, 2)) - .7 + 1.5 * noise(q, 1 / 16, 611, 2)).reshape(T.shape)
        r = r - 14 * np.maximum(ss(1.15, 1.35, np.abs(T)), np.maximum(ss(1066, 1048, z), ss(1318, 1336, z))); v = flank_xyz(T, z, r).reshape(-1, 3); i = np.arange(nt * nz).reshape(nz, nt); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); f = np.vstack([np.c_[a, b, c], np.c_[a, c, d]]); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); o = ((v[f[:, 0]] - [-FAX[0], FAX[1], 0]) * [1, 1, 0] * n).sum(); out.append((v, f if o > 0 else f[:, ::-1], np.zeros(len(v), int)))
    return dict(hi=out[0], lo=out[1], w=trunk_w)
ROPE_Z = lambda t: 1021 - 21 * np.maximum(0, np.cos(t)) ** 8 + 4 * np.sin(3 * t)
def rope_path(t, cloth, sink=4.5):
    """Centre line of the belt on the trousers: rays from outside onto the cloth at the height of the rope, smoothed, its middle 4.5 mm outside it."""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    T = np.arange(720) * TAU / 720; tr = Tree(*cloth); o = np.c_[320 * np.sin(T), -320 * np.cos(T), ROPE_Z(T)]; d = np.c_[-np.sin(T), np.cos(T), 0 * T]; R = np.max([320 - np.nan_to_num(tr.ray(o + [0, 0, h], d, 320.)[0], nan=250, posinf=250) for h in (-7, 0, 7)], 0); R = gaussian_filter1d(maximum_filter1d(R, 9, mode='wrap'), 7, mode='wrap'); r = np.interp(np.asarray(t) % TAU, np.r_[T, TAU], np.r_[R, R[0]]) + sink
    return np.c_[r * np.sin(t), -r * np.cos(t), ROPE_Z(t)]
def waist_w(v): s = spine_share(v[:, 2]); return dense({'Pelvis': 1 - s, 'Spine': s}, len(v))
def strands(path, ref, R, r, turns, n, cyclic, taper=None):
    """Three real strands twisted round a path, each with its own fibres."""
    d, X, Y = frames(path, ref) if not cyclic else ref; m = len(path); t = np.arange(m) / m; tp = np.ones(m) if taper is None else taper; out = []; ph = np.arange(n) * TAU / n
    for s in range(3):
        a = TAU * (turns * t + s / 3); c = path + (R * tp)[:, None] * (np.cos(a)[:, None] * X + np.sin(a)[:, None] * Y); D = unit(np.gradient(c, axis=0)); u = unit(c - path); u = unit(u - D * (D * u).sum(1)[:, None]); w = np.cross(D, u)
        rr = (r * tp)[:, None] * (1 + .07 * np.cos(9 * ph[None] + 40 * TAU * t[:, None]) + .05 * np.cos(5 * ph[None] - 60 * TAU * t[:, None])); v, f = loft(c[:, None] + rr[:, :, None] * (np.cos(ph)[None, :, None] * u[:, None] + np.sin(ph)[None, :, None] * w[:, None]), cyclic); out.append((v, f, 6))
    return out
def rope(cloth_hi, cloth_lo):
    t = np.arange(1500) * TAU / 1500; p = rope_path(t, cloth_hi); d = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)); rad = unit(np.c_[np.sin(t), -np.cos(t), 0 * t]); rad = unit(rad - d * (d * rad).sum(1)[:, None]); Y = np.cross(d, rad); H = strands(p, (d, rad, Y), 5.0, 5.3, 30, 12, True)
    t = np.arange(30) * TAU / 30; p = rope_path(t, cloth_lo); rad = np.c_[np.sin(t), -np.cos(t), 0 * t]; a = np.arange(5) * TAU / 5 + .3; v, f = loft(p[:, None] + 9.9 * (np.cos(a)[None, :, None] * rad[:, None] + np.sin(a)[None, :, None] * np.array([0, 0, 1.])), True)
    return dict(hi=cat(H), lo=(v, f, np.full(len(v), 6)), w=waist_w)
def knot():
    H = []; Lo = []; at = lambda s, j: np.array([s * (8 + 3 * j), -133 - 1.6 * j, 980 - j * (17 + s * 4.8)])
    # two bights that cross in front of the belt and a turn round them
    for s in (-1, 1):
        k = [(s * 30, -115, 1004, 8), (s * 13, -128, 1009, 8.5), (-s * 6, -137, 1003, 8.5), (-s * 10, -139, 991, 8.5), (s * 2, -138, 982, 8)] + [tuple(at(s, j)) + (8 - .15 * j,) for j in (.6, 1, 2, 3, 4, 5, 6)]
        t = np.linspace(0, 1, 420); q = spline(k, t); tp = q[:, 3] / 9.6; H += strands(q[:, :3], (0, 1, 0), 4.5, 4.7, 13, 10, False, tp)
        t = np.r_[0, .12, .22, .33, .55, .78, 1]; q = spline(k, t); d, X, Y = frames(q[:, :3], (0, 1, 0)); a = np.arange(4) * TAU / 4 + .78; r = 1.08 * q[:, 3] * np.r_[np.ones(6), .96]; Lo.append(loft(q[:, None, :3] + r[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None])) + (6,))
        e = at(s, 6); rr = np.random.default_rng(7 + s)
        for i in range(14):        # frayed end
            a = rr.uniform(0, TAU); l = rr.uniform(16, 34); o = np.array([np.cos(a), np.sin(a) * .8, 0]); z = np.array([0, 0, -1.]); c = np.array([e + o * 3.4, e + o * 5.5 + z * l * .5, e + o * rr.uniform(5, 11) + z * l]); H.append(loft(shaft(np.c_[c, [1.8, 1.4, .5]], np.linspace(0, 1, 14), 6, lambda th, t: 1 + 0 * th)) + (6,))
        for i in range(3): a = i * TAU / 3 + .5 * s; o = np.array([np.cos(a), np.sin(a) * .7, 0]); l = (33, 23, 28)[i]; Lo.append(loft(shaft(np.c_[[e + o * 2 + (0, 0, 4), e + o * 5 - (0, 0, l * .5), e + o * 8 - (0, 0, l)], [6, 4.4, .9]], np.array([0, .5, 1.]), 3, lambda th, t: 1 + 0 * th)) + (6,))
    k = [(-16, -124, 989, 8), (-12, -139, 993, 8.5), (0, -146, 996, 9), (12, -139, 999, 8.5), (16, -124, 1002, 8)]; t = np.linspace(0, 1, 160); q = spline(k, t); H += strands(q[:, :3], (0, 0, 1), 4.5, 4.8, 4, 10, False, np.ones(160)); q = spline(k, np.linspace(0, 1, 5)); d, X, Y = frames(q[:, :3], (0, 0, 1)); a = np.arange(6) * TAU / 6; Lo.append(loft(q[:, None, :3] + 9.4 * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None])) + (6,))
    def w(v):
        out = np.zeros((len(v), len(NAMES))); z = v[:, 2]
        for s in (-1, 1):
            on = (np.sign(v[:, 0]) == s) | (v[:, 0] == 0) & (s > 0); j = np.interp(-z, [-980, -980 + 6 * (17 + s * 4.8)], [0, 6]); j = np.where(z > 980, 0, np.where(z < 980 - 6 * (17 + s * 4.8), 6, j)); ch = [f'Cord{s}_{i}' for i in range(3)]; P_ = np.interp(j, [.3, 1.4], [1, 0]); c0 = np.minimum(1 - P_, np.interp(j, [2, 3], [1, 0])); c2 = np.interp(j, [4, 5], [0, 1]); c1 = 1 - P_ - c0 - c2
            for n_, x in zip(['Pelvis'] + ch, (P_, c0, c1, c2)): out[on, NAMES.index(n_)] = x[on]
        s_ = spine_share(z) * out[:, NAMES.index('Pelvis')]; out[:, NAMES.index('Pelvis')] -= s_; out[:, NAMES.index('Spine')] += s_
        return out
    return dict(hi=cat(H), lo=cat(Lo), w=w)
def band():
    sk = np.load(N / 'head_raw.npz'); tr = Tree(sk['v'], sk['f'].astype(int)); T = np.arange(720) * TAU / 720; zc = lambda t: 1671 + 17 * np.sin(t) + 3 * np.cos(t); hw = lambda t: 19.5 + 2.2 * np.sin(2 * t + .4) + 1.4 * np.sin(5 * t); S = np.linspace(-1.05, 1.05, 22); R = np.zeros((22, 720)); c0 = np.array([0, -18.])
    for i, s in enumerate(S):
        z = zc(T) + s * hw(T); o = np.c_[np.sin(T) * 150, c0[1] - np.cos(T) * 150, z]; d = np.c_[-np.sin(T), np.cos(T), 0 * T]; h = tr.ray(o, d, 200.)[0]; R[i] = np.clip(150 - np.nan_to_num(h, nan=60), 55, 118)
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d, gaussian_filter
    R = gaussian_filter1d(maximum_filter1d(R, 9, axis=1, mode='wrap'), 5, axis=1, mode='wrap'); R = gaussian_filter1d(R, 2.2, axis=0); tk = np.pi - .42; bi = lambda s, t: _bil(R, (s + 1.05) / 2.1 * 21, (t % TAU) / TAU * 720)
    def rad(s, t, fine):
        g = np.abs(np.angle(np.exp(1j * (t - tk)))); pull = bell(g, 0, .55); s2 = s; o = 2.8 + 0 * s                         # two turns of a torn strip: a step where the upper turn ends, creases that run to the knot
        o += 1.6 * ss(-.06, .06, s - .30 * np.sin(t + .6) - .10) ; o += 1.5 * bell(s, .62 - .30 * pull, .13) + 1.3 * bell(s, -.55 + .32 * pull + .08 * np.sin(3 * t), .12) - .8 * bell(s, .05 + .1 * np.sin(2 * t), .08); o += 2.4 * pull * bell(s, 0, .5); o -= .6 * np.abs(s) ** 6
        if fine: q = np.c_[np.ravel(np.sin(t)) * 95, np.ravel(np.cos(t)) * 95, np.ravel(s) * 20]; o += (.9 * noise(q, (1 / 22, 1 / 22, 1 / 5.), 71, 3) + .35 * noise(q, (1 / 7, 1 / 7, 1 / 2.2), 72, 2)).reshape(np.shape(o)) + .13 * np.sin(t * 296) * np.sin(s * 62)
        return bi(s, t) + o
    def edge(t, fine): return (1 + .035 * np.sin(17 * t + 2 * np.sin(5 * t)) + .02 * np.sin(41 * t)) if fine else 1 + 0 * t
    out = []
    for nt, so, fine in ((900, np.linspace(-1, 1, 44), 1), (24, np.array([-1, -.4, .3, 1.]), 0)):
        t = np.arange(nt) * TAU / nt + (0 if fine else tk); s = np.repeat(so[None], nt, 0) * edge(t, fine)[:, None]; tt = np.repeat(t[:, None], len(so), 1); r = rad(s, tt, fine); z = zc(tt) + s * hw(tt); ring = np.stack([np.sin(tt) * r, c0[1] - np.cos(tt) * r, z], -1)
        ri = bi(np.clip(s[:, [-1, 0]], -1.05, 1.05), tt[:, :2]) - 4.5; zi = z[:, [-1, 0]] * .75 + zc(tt[:, :2]) * .25; inn = np.stack([np.sin(tt[:, :2]) * ri, c0[1] - np.cos(tt[:, :2]) * ri, zi], -1); v, f = loft(np.concatenate([ring, inn], 1), True); out.append([(v, f, 5)])
    # flat knot behind his left ear side and two short torn tails lying on the skull
    kp = lambda t, s, o: np.array([np.sin(t) * (float(bi(np.array(s), np.array(t))) + o), c0[1] - np.cos(t) * (float(bi(np.array(s), np.array(t))) + o), float(zc(t) + s * hw(t))]); K = kp(tk, 0, 6); nrm = unit(np.array([np.sin(tk), -np.cos(tk), 0])); tg = np.array([np.cos(tk), np.sin(tk), 0])
    for fine, (m, n) in ((1, (40, 72)), (0, (5, 7))):
        ph = np.linspace(-np.pi / 2, np.pi / 2, m + (0 if fine else 0)); ph[0] += .25; ph[-1] -= .25; th = np.arange(n) * TAU / n; q = K + np.sin(ph)[:, None, None] * 13 * tg + (np.cos(ph)[:, None] * np.cos(th))[:, :, None] * 16 * np.array([0, 0, 1.]) + (np.cos(ph)[:, None] * np.sin(th))[:, :, None] * 9.5 * nrm
        if fine: a = np.repeat(ph[:, None], n, 1); b = np.repeat(th[None], m, 0); dd = 1.6 * np.sin(5 * b + 3 * a) + .9 * np.sin(11 * b - 5 * a); q = q + unit(q - K) * dd[:, :, None]
        out[1 - fine].append(loft(q) + (5,))
    for i, (dx, ln, w0, w1) in enumerate(((-9, 74, 8, 13), (8, 52, 7.5, 11))):
        for fine in (1, 0):
            m, n = (60, 24) if fine else (4, 2); u = np.linspace(0, 1, m); rows = []
            for x in u:
                hh = K[2] - 6 - ln * x; mid = K + tg * (dx * (1 + 1.1 * x) + 3 * np.sin(5 * x + i)); h = tr.ray((mid * [1, 1, 0] + [0, 0, hh] + nrm * 60)[None], -nrm[None], 120.)[0][0]; base = mid * [1, 1, 0] + [0, 0, hh] + nrm * (60 - (h if np.isfinite(h) else 62)); wd = w0 + (w1 - w0) * x; c = np.linspace(-1, 1, n)
                off = 5.5 * (1 - x) ** 2 + (3.2 if fine else 6.0) + (1.6 * np.sin(c * 4 + 5 * x) + .5 * np.sin(c * 11) if fine else 0 * c); z = -(np.abs(np.sin(c * 5 + i)) * 7 + np.abs(np.sin(c * 13)) * 3 if fine else np.array([3, 9][::1 if i else -1])) * (x > .97) if n > 2 or x > .97 else 0 * c
                front = base + tg * (c * wd)[:, None] + nrm * off[:, None] + np.outer(np.broadcast_to(z, n), [0, 0, 1.]); back = front[::-1] - nrm * 2.4; rows.append(np.vstack([front, back]))
            out[1 - fine].append(loft(rows) + (5,))
    return dict(hi=cat(out[0]), lo=cat(out[1]), w=lambda v: dense({'Head': np.ones(len(v))}, len(v)))
def _bil(R, a, b):
    a = np.clip(np.asarray(a, float), 0, R.shape[0] - 1.001); b = np.asarray(b, float); i = np.floor(a).astype(int); j = np.floor(b).astype(int); f = a - i; g = b - j; n = R.shape[1]; return (R[i, j % n] * (1 - g) + R[i, (j + 1) % n] * g) * (1 - f) + (R[i + 1, j % n] * (1 - g) + R[i + 1, (j + 1) % n] * g) * f
ALL = dict(Shins=shins, Splinters=stump_bones, Ribs=ribs, Flank=flankpad, Rope=rope, Knot=knot, Band=band, ElbowBones=elbow_bones)
