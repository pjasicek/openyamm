"""Paint of the clay pictures: eyes with a round iris and pupil, brows and lips, read per small triangle from the place on the head in the bind pose, so that detailed and game mesh carry
the same marks. Only for pictures; the texture comes later."""
import numpy as np
import body, headgear
from mh import *
LIP, BROW = np.array([.40, .17, .14]), np.array([.15, .085, .035]); SKY = dict(white=[.60, .58, .55], ring=[.03, .05, .07], iris=[.13, .21, .28], pupil=[.008, .008, .01])
BR = np.array([[.0105, .0112, .0026], [.020, .0150, .0030], [.030, .0184, .0027], [.039, .0188, .0020], [.0485, .0138, .0008]])       # brow: x, height over the eye, half thickness
class Paint:
    def __init__(s, K):
        L = body.json.loads((P / 'scripts/face_ids.json').read_text())['LIP']; s.K = K; s.eye = K.eye; s.ball = headgear.ball(K); up, lo = K.B[L[4][9:]], K.B[L[4][:10]]; seam = K.B[L[0][5:11]].mean(0); s.xc = seam[0] + .0004; s.zs = seam[2]; o = np.argsort(up[:, 0]); s.u = up[o]; o = np.argsort(lo[:, 0]); s.l = lo[o]
    def __call__(s, p, col, eye, skin=True):
        """p: middles of the triangles in the bind pose, col: their colours, eye: which are eyeball."""
        c = np.array(col, float); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; e = s.eye; b, br = s.ball; q = np.c_[x, y, z] - b; a = np.hypot(q[:, 0], q[:, 2] - headgear.GAZE); I = headgear.IRIS
        for lim, k in ((9, 'white'), (I, 'ring'), (I * .90, 'iris'), (I * .40, 'pupil')): c[eye & (a < lim)] = SKY[k]
        f = skin & ~eye & (y < e[1] + .012) & (x < .07); t = ss(1, .80, x / s.xc); m = f & (x < s.xc) & (z < s.zs + (np.interp(x, s.u[:, 0], s.u[:, 2]) - s.zs) * t + .0006) & (z > s.zs + (np.interp(x, s.l[:, 0], s.l[:, 2]) - s.zs) * t - .0004); c[m] = LIP
        h = z - e[2]; m = f & (x > BR[0, 0]) & (x < BR[-1, 0]) & (np.abs(h - np.interp(x, BR[:, 0], BR[:, 1])) < np.interp(x, BR[:, 0], BR[:, 2])); c[m] = BROW; return c
def fine(v, f, n, sel, times=2):
    """Triangles sel cut into four, `times` times, without a change of form: points, normals and faces; also the old face of each new one and its shares of the three corners."""
    k = 1 << times; B = []
    for i in range(k):
        for j in range(k - i):
            q = lambda a, b: np.array([k - a - b, a, b]) / k
            B.append([q(i, j), q(i + 1, j), q(i, j + 1)]); B.append([q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]) if i + j < k - 1 else None
    B = np.array(B); g = f[sel]; m = len(B); X = np.einsum('bkc,tcx->tbkx', B, v[g]).reshape(-1, 3); Nn = np.einsum('bkc,tcx->tbkx', B, n[g]).reshape(-1, 3); r = np.flatnonzero(~sel); src = np.r_[r, np.repeat(np.flatnonzero(sel), m)]; F = np.vstack([f[r], np.arange(len(X)).reshape(-1, 3) + len(v)]); bary = np.vstack([np.full((len(r), 3), 1 / 3), np.tile(B.mean(1), (len(g), 1))])
    return np.vstack([v, X]), F, np.vstack([n, Nn / (np.linalg.norm(Nn, axis=1)[:, None] + 1e-12)]), src, bary
def painted(PT, v, f, col, eye, rest=None, times=2, skin=None):
    """Everything fast.draw needs for a picture of the head: v, f, colours, normals. rest: the points in the bind pose if v is posed."""
    import fast
    R = v if rest is None else rest; c = R[f].mean(1); e = PT.eye; sel = eye | ((True if skin is None else skin) & (c[:, 1] < e[1] + .02) & (np.abs(c[:, 0]) < .062) & (np.abs(c[:, 2] - e[2] + .022) < .058)); V, F, N, src, b = fine(v, f, fast.vnormals(v, f), sel, times); p = np.einsum('tc,tcx->tx', b, R[f[src]]); return V, F, PT(p, col[src], eye[src], True if skin is None else skin[src]), N
class Face:
    """The game mesh with a finely cut face for pictures, ready for any pose; the eyes are cut finer still."""
    def __init__(s, PT, V, F, col, eye, skin, times=3):
        c = V[F].mean(1); e = PT.eye; s.F = F; s.sel = [eye, None]; s.times = (5, times); _, f, _, src, b = fine(V, F, V * 0 + 1, eye, s.times[0]); s.f1 = f; near = skin & (c[:, 1] < e[1] + .02) & (np.abs(c[:, 0]) < .062) & (np.abs(c[:, 2] - e[2] + .022) < .058)
        s.sel[1] = (near & ~eye)[src]; V1, _, _, _, _ = fine(V, F, V * 0 + 1, eye, s.times[0]); _, f2, _, s2, b2 = fine(V1, f, V1 * 0 + 1, s.sel[1], s.times[1]); p = np.einsum('tc,tcx->tx', b2, V1[f[s2]]); o = src[s2]; s.col = PT(p, col[o], eye[o], skin[o])
    def __call__(s, v):
        import fast
        x, f, n, _, _ = fine(v, s.F, fast.vnormals(v, s.F), s.sel[0], s.times[0]); x, f, n, _, _ = fine(x, f, n, s.sel[1], s.times[1]); return x, f, s.col, n
