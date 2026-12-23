"""Clean game-mesh shapes that a plain reduction cannot give: the breastplate as a fitted surface with exact openings (points go where the
error is largest), the hem and the ribs of the arm holes, the wound with its bent edge and ribs. Used by low.py."""
import math
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates
P = Path(__file__).resolve().parents[1]; D = np.load(P / 'work/p_cuirass.npz'); CY = float(D['CY']); SF, TH, UP = D['S'], D['th'], D['up']; Z0, ZC, KT, KE = 1.04, 1.38, .135, .150
S_ = np.r_[UP[:100] - Z0, ZC - Z0 + KE * UP[100:]]      # length along the surface upwards; angle around is scaled by KT
def flat(p):
    """Surface point -> (around, up) in metres."""
    p = np.atleast_2d(p); h = np.hypot(p[:, 0], CY - p[:, 1]); return np.c_[KT * np.arctan2(p[:, 0], CY - p[:, 1]), np.where(p[:, 2] < ZC, p[:, 2] - Z0, ZC - Z0 + KE * np.arctan2(p[:, 2] - ZC, h))]
def surf(q):
    q = np.atleast_2d(q); a = (q[:, 0] / KT + math.pi) % (2 * math.pi) / (2 * math.pi) * 360; b = np.interp(q[:, 1], S_, np.arange(len(S_))); return np.stack([map_coordinates(SF[..., i], [b, a], order=1, mode='nearest') for i in range(3)], -1)
def inside(q, poly):
    x, y = q[:, 0], q[:, 1]; c = np.zeros(len(q), bool)
    for i in range(len(poly)): a, b = poly[i - 1], poly[i]; c ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-15) + a[0])
    return c
def segd(q, poly):
    d = np.full(len(q), 9.)
    for i in range(len(poly)): a, b = poly[i - 1], poly[i]; e = b - a; t = np.clip(((q - a) @ e) / (e @ e + 1e-15), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[:, None] * e, axis=1))
    return d
W2 = 2 * math.pi * KT
def cuirass(budget, rim):
    hem = D['hem'][::3]; gx = D['gash']; g3 = np.array([surf([[0, 0]])[0]] * len(gx)); fr = np.zeros(len(gx))
    for i, (x, z) in enumerate(gx): t = np.linspace(-1.5, 0, 600); s = surf(np.c_[KT * t, np.full(600, z - Z0)]); g3[i] = s[np.argmin(np.abs(s[:, 0] - x))]
    HL, HR = flat(hem), flat(hem * [-1, 1, 1]); GA = flat(g3); RI = flat(rim[::2]); o = np.argsort(RI[:, 0]); RI = RI[o]; bot = np.c_[np.linspace(-W2 / 2, W2 / 2, 19)[:-1], np.full(18, 1.062 - Z0)]
    top = lambda x: np.interp(x, np.r_[RI[:, 0] - W2, RI[:, 0], RI[:, 0] + W2], np.tile(RI[:, 1], 3)); r = np.random.default_rng(3); c = GA.mean(0); lip = c + (GA - c) * 1.18 + (GA - c) / np.linalg.norm(GA - c, axis=1)[:, None] * .007
    Q = np.concatenate([HL, HR, GA, RI, bot, lip]); X = np.concatenate([hem, hem * [-1, 1, 1], g3, rim[::2][o], surf(bot), surf(lip)]); nh = len(HL); G0 = 2 * nh; nb = len(Q); GI = np.arange(G0, G0 + len(GA)); out = np.c_[g3[:, 0], g3[:, 1] - CY]; out = np.c_[out / np.linalg.norm(out, axis=1)[:, None], 0 * out[:, 0]]; X[GI] += out * (.0035 + .0055 * r.random(len(GI)))[:, None]      # the torn edge is bent outwards
    gx_, gy_ = np.meshgrid(np.linspace(-W2 / 2, W2 / 2, 241)[:-1], np.linspace(.024, S_[-1] * .98, 130)); E = np.c_[gx_.ravel(), gy_.ravel()]; ok = E[:, 1] < top(E[:, 0]) - .006; bd = np.minimum(np.minimum(segd(E, HL), segd(E, HR)), segd(E, lip)); ok &= ~inside(E, HL) & ~inside(E, HR) & ~inside(E, lip) & (bd > .009); E = E[ok]; T = surf(E); wt = np.where(T[:, 1] < CY, 1.25, .8)
    def mesh():
        A = np.concatenate([Q, Q - [W2, 0], Q + [W2, 0]]); n = len(Q); t = Delaunay(A).simplices; c_ = A[t].mean(1); k = (c_[:, 0] >= -W2 / 2) & (c_[:, 0] < W2 / 2) & (c_[:, 1] < top(c_[:, 0]) + 1e-4) & (c_[:, 1] > .0215); t, c_ = t[k], c_[k]
        for h in (HL, HR, GA): m = ~inside(c_, h); t, c_ = t[m], c_[m]
        return A, t, n
    while True:
        A, t, n = mesh()
        if len(t) >= budget: break
        d = Delaunay(A); s = d.find_simplex(E); tr = d.transform[s]; b = np.einsum('nij,nj->ni', tr[:, :2], E - tr[:, 2]); b = np.c_[b, 1 - b.sum(1)]; Y = np.einsum('ni,nij->nj', b, np.tile(X, (3, 1))[d.simplices[s]]); e = np.linalg.norm(Y - T, axis=1) * wt; took = []
        for i in np.argsort(-e)[:400]:
            if all(np.linalg.norm(E[i] - E[j]) > .030 for j in took): took.append(i)
            if len(took) >= 6: break
        Q = np.concatenate([Q, E[took]]); X = np.concatenate([X, T[took]])
    t = t % n; q = X[t]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); t = t if (nn * (q.mean(1) - [0, CY, 1.30])).sum() > 0 else t[:, ::-1];                # one turn for all: a fold in the plate must not flip single faces
    print('cuirass', len(t), 'tris, worst error mm', round(float(e.max()) * 1000, 1)); return X, t, X[GI]
def hem():
    """Rolled edge of the left arm hole: three visible sides of a round bar."""
    c = D['hem'][::3]; n = len(c); m = c.mean(0); t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; o = c - m; o[:, 0] = 0; o -= t * (o * t).sum(1)[:, None]; o /= np.linalg.norm(o, axis=1)[:, None]; u = np.cross(t, o); u *= np.sign(u[:, :1]); r = .0072; sec = [(1.0, -.25), (.62, .80), (-.55, .85), (-1.05, .0), (-.7, -.9), (1.0, -.25)]
    v = np.concatenate([c + r * (a * o + b * u) for a, b in sec]); f = np.array([x for i in range(len(sec) - 1) for j in range(n) for x in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]); q = v[f]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); d = q.mean(1) - c[f % n].mean(1); return v, (f if (nn * d).sum() > 0 else f[:, ::-1])
def niche(hv):
    """Ribs in the arm hole: a net pressed on the sculpt from outside, wide enough to end behind the hem."""
    from scipy.spatial import cKDTree
    c = D['hem'][::4]; n = len(c); m = c.mean(0); t = cKDTree(hv[:, 1:]); v = [list(p) for p in c]      # the first ring runs inside the hem bar, so nothing opens between them
    for k_ in (.84, .52, 0):
        for p in (m + (c - m) * k_ if k_ else m[None]): k = t.query_ball_point(p[1:], .006); x = max(hv[k, 0]) if len(k) else .12; v.append([min(x, p[0] - .004), p[1], p[2]])
    v = np.array(v); f = np.array([x for i in (0, 1) for j in range(n) for x in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))] + [(2 * n + j, 2 * n + (j + 1) % n, 3 * n) for j in range(n)]); q = v[f]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return v, (f if nn[:, 0].sum() > 0 else f[:, ::-1])
def wound(ring, hv):
    """Behind the torn edge: the metal's thickness, a dark hollow and two ribs."""
    n = len(ring); c = ring.mean(0); inn = -np.r_[c[0], c[1] - CY, 0]; inn /= np.linalg.norm(inn); r1 = c + (ring - c) * 1.10 + inn * .011; r2 = c + (ring - c) * 1.45 + inn * .030; v = np.concatenate([ring, r1, r1 * 1, r2, [c + inn * .040]]); f1 = [x for j in range(n) for x in ((j, (j + 1) % n, n + (j + 1) % n), (j, n + (j + 1) % n, n + j))]; f2 = [x for j in range(n) for x in ((2 * n + j, 2 * n + (j + 1) % n, 3 * n + (j + 1) % n), (2 * n + j, 3 * n + (j + 1) % n, 3 * n + j), (3 * n + j, 3 * n + (j + 1) % n, 4 * n))]
    def face(f): f = np.array(f); q = v[f]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return f if (nn * (c + inn * .004 - q.mean(1))).sum() > 0 else f[:, ::-1]
    A = (v[:2 * n], face(f1)); B = (v[2 * n:], face(f2) - 2 * n); C_ = []
    for z in (1.262, 1.226, 1.190):                        # the same ribs as in the sculpt (armour.py)
        th = np.linspace(-.92, -.32, 5); q = []
        for a in th: zq = z - .02 * (a + .75); s = surf([[KT * a, zq - Z0]])[0]; h = np.r_[s[0], s[1] - CY, 0]; L = np.linalg.norm(h); q.append(np.r_[h[:2] / L * (L - .0185) + [0, CY], zq])
        q = np.array(q); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; o = q - [0, CY, 0]; o[:, 2] = 0; o /= np.linalg.norm(o, axis=1)[:, None]; u = np.cross(t, o); C_.append(np.stack([q + o * .0085, q + u * .0100, q - o * .006, q - u * .0100], 1))
    vr, fr = [], []
    for R in C_:
        b = sum(len(x) for x in vr); k = len(R); vr.append(R.reshape(-1, 3)); g = np.array([x for i in range(k - 1) for j in range(4) for x in ((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4), (i * 4 + j, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j))]); q = R.reshape(-1, 3)[g]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); d = q.mean(1) - R.mean(1)[g.min(1) // 4]; fr.append((g if (nn * d).sum() > 0 else g[:, ::-1]) + b)
    return A, B, (np.concatenate(vr), np.concatenate(fr))

def coherent(v, f):
    """All faces turned the same way round, outward by volume."""
    from collections import defaultdict
    f = np.array(f); _, w = np.unique(np.round(v, 6), axis=0, return_inverse=True); w = w.reshape(-1); E = defaultdict(list)
    for i, t in enumerate(f):
        for a, b in ((0, 1), (1, 2), (2, 0)): x, y = w[t[a]], w[t[b]]; E[(min(x, y), max(x, y))].append((i, x < y))
    adj = defaultdict(list)
    for q in E.values():
        if len(q) == 2: (i, a), (j, b) = q; adj[i].append((j, a == b)); adj[j].append((i, a == b))
    done, flip = np.zeros(len(f), bool), np.zeros(len(f), bool)
    for s in range(len(f)):
        if done[s]: continue
        done[s] = True; st, isl = [s], [s]
        while st:
            i = st.pop()
            for j, bad in adj[i]:
                if not done[j]: done[j] = True; flip[j] = flip[i] ^ bad; st.append(j); isl.append(j)
        g = np.where(flip[isl][:, None], f[isl][:, ::-1], f[isl]); q = v[g]; c = q.mean((0, 1)); vol = np.einsum('ij,ij->', q[:, 0] - c, np.cross(q[:, 1] - c, q[:, 2] - c))
        if vol < 0: flip[isl] = ~flip[isl]
    return v, np.where(flip[:, None], f[:, ::-1], f)
