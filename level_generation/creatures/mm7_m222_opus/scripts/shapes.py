"""Tools for the parts (no Blender): the bare skin as a target for rays, smooth curves, tubes, grids. A part is (V, list of faces); every part function takes the
resolution as arguments, so the detailed mesh and the game mesh are the same shape."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
import body, fast
from mh import *
class Skin:
    """The bare body with its strokes: cage (B, F quads, W weights by MakeHuman bone) and the finer mesh (V, f triangles, w)."""
    def __init__(s):
        import sculpt
        s.B, s.F, s.J, s.names, s.W = body.build(log=False); s.M = mirror_map(); s.S1, s.F1 = subdivide(NB, s.F.tolist()); s.f = tris(s.F1); s.w = s.S1 @ s.W; V0 = s.S1 @ s.B; s.eye = s.J['eye.L'][0]; s.EZ = s.eye[2]
        g = lambda W, *k: W[:, [i for i, n in enumerate(s.names) if n.startswith(k)]].sum(1); s.of = g; ARM = ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); s.arm = g(s.w, *ARM); s.barm = g(s.W, *ARM)
        s.strokes = sculpt.lay(V0, s.f, s.arm, s.EZ); s.V, s.dv = sculpt.shape(V0, normals(V0, s.F1), s.strokes); s.B = sculpt.shape(s.B, normals(s.B, s.F), s.strokes)[0]
        q = np.linalg.norm(target('l-ear-trans-up') + target('r-ear-trans-up'), axis=1)[:NB]; s.bear = q > .5 * q.max(); s.ear = (s.S1 @ s.bear.astype(float)) > .01; s.torso = s.f[(s.arm[s.f] < .35).all(1)]; s.head = s.f[(~s.ear[s.f]).all(1) & (s.V[s.f][:, :, 2] > 1.40).all(1)]
    def cast(s, O, D, f=None, far=True): return fast.cast(O, D, s.V, s.f if f is None else f, far)      # distance along unit rays to the triangles f, nan without a hit
def split(F, d):
    """Triangles cut along d = 0 (for pictures; in the game the hem is painted): new points as (a, b, share), new triangles, which old one each came from."""
    P_, ix, T, src = [], {}, [], []; n = len(d)
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in ix: ix[k] = n + len(P_); P_.append((*k, d[k[0]] / (d[k[0]] - d[k[1]])))
        return ix[k]
    s = d > 0; m = s[F].sum(1); keep = np.nonzero((m == 0) | (m == 3))[0]
    for i in np.nonzero((m == 1) | (m == 2))[0]:
        t = [int(q) for q in F[i]]; j = next(j for j in range(3) if s[t[j]] != s[t[(j + 1) % 3]] and s[t[j]] != s[t[(j + 2) % 3]]); a, b, c = t[j], t[(j + 1) % 3], t[(j + 2) % 3]; ab, ac = mid(a, b), mid(a, c); T += [(a, ab, ac), (ab, b, c), (ab, c, ac)]; src += [i] * 3
    return (np.array(P_) if P_ else np.zeros((0, 3))), np.vstack([F[keep], np.array(T, int).reshape(-1, 3)]), np.r_[keep, np.array(src, int)]
def noise(x, y, seed=0, n=6, lo=.6, hi=2.4):
    r = np.random.default_rng(seed); o = 0
    for _ in range(n): a, b, c = r.uniform(lo, hi), r.uniform(lo, hi), r.uniform(0, 6.283); o = o + np.sin(a * x * r.choice([-1, 1]) + b * y + c)
    return o / n
def curve(P, n, t=None):
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(s / s[-1], P)(np.linspace(0, 1, n) if t is None else t)
def frames(C, up=None):
    T = unit(np.gradient(C, axis=0)); a = np.asarray(up, float) if up is not None else np.eye(3)[np.abs(T[0]).argmin()]; N = np.zeros_like(T); n = a - T[0] * (a @ T[0])
    for i in range(len(T)): n = n - T[i] * (n @ T[i]); n = n / np.linalg.norm(n); N[i] = n
    return T, N, np.cross(T, N)
def grid(nr, nc, wrap=False, flip=False, base=0):
    f = [(r * nc + c, r * nc + (c + 1) % nc, (r + 1) * nc + (c + 1) % nc, (r + 1) * nc + c) for r in range(nr - 1) for c in range(nc if wrap else nc - 1)]; return [tuple(base + i for i in (q[::-1] if flip else q)) for q in f]
def tube(C, r, k=6, up=None, cap=(True, True), section=None):
    """Tube along points C, radius r (n or scalar). section: function of angle -> radius factor."""
    C = np.asarray(C, float); n = len(C); T, N, Bn = frames(C, up); a = np.arange(k) * 2 * np.pi / k; r = np.broadcast_to(r, (n,)); g = np.ones(k) if section is None else section(a)
    V = (C[:, None] + (r[:, None] * g[None])[..., None] * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * Bn[:, None])).reshape(-1, 3); F = grid(n, k, True)
    if cap[0]: V = np.vstack([V, C[0]]); F += [(len(V) - 1, (i + 1) % k, i) for i in range(k)]
    if cap[1]: b = (n - 1) * k; V = np.vstack([V, C[-1]]); F += [(len(V) - 1, b + i, b + (i + 1) % k) for i in range(k)]
    return V, F
def join(*p):
    V, F, n = [], [], 0
    for v, f in p: V.append(np.asarray(v, float)); F += [tuple(int(i) + n for i in q) for q in f]; n += len(v)
    return np.vstack(V), F
def mirror(p): v, f = p; return v * [-1, 1, 1], [q[::-1] for q in f]
def tri(F): return np.array([t for q in F for t in ([q] if len(q) == 3 else [(q[0], q[1], q[2]), (q[0], q[2], q[3])])], int)

def unweld(V, F, deg=40.):
    """Own points on both sides of every edge sharper than deg, so that smooth shading stops there: (which old point each new one is, triangles)."""
    n = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) + 1e-15); c = np.cos(np.radians(deg)); ed = {}; at = {}
    for k, t in enumerate(F):
        for a, b in zip(t, np.roll(t, -1)): ed.setdefault((min(a, b), max(a, b)), []).append(k)
        for a in t: at.setdefault(int(a), []).append(k)
    G, src = F.copy(), list(range(len(V)))
    for v, fs in at.items():
        root = {k: k for k in fs}
        def top(k):
            while root[k] != k: k = root[k]
            return k
        for k in fs:
            for o in F[k]:
                if o != v:
                    q = ed[min(o, v), max(o, v)]
                    if len(q) == 2 and n[q[0]] @ n[q[1]] > c: root[top(q[0])] = top(q[1])
        g = {}
        for k in fs: g.setdefault(top(k), []).append(k)
        for l in list(g.values())[1:]:
            src.append(v)
            for k in l: G[k][F[k] == v] = len(src) - 1
    return np.array(src), G
