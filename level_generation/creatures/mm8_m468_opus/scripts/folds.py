"""folds.py: the expression (28 Dec): frown, folds over the nose, round the eyes and from the nostrils to the snarling mouth, tense upper lip. One table for the detailed skin (move), the game mesh (move, broad forms only) and the paint (dark, light).
LINES: points (x, z) in mm in the front view, his left side, mirrored with a small difference; depth, half width, lift of the skin beside it (mm), side of the lift (1 away from the middle of the face, -1 towards it, 0 both), distance and width of the lift, how dark it is painted."""
import sys
from geo import *
from scipy.spatial import cKDTree
LINES = {
 'frown': ([(5.2, 1791.5), (4.4, 1798), (5.0, 1806), (7.6, 1814.5)], 1.7, 1.5, 1.2, 1, 3.6, 3.0, .75),
 'frown2': ([(11.5, 1799.5), (11.2, 1806), (14.0, 1813.5)], .9, 1.3, .5, 1, 3.0, 2.4, .5),
 'root': ([(-10.0, 1790.2), (-4.5, 1788.2), (0, 1787.6), (4.5, 1788.2), (10.0, 1790.2)], 1.5, 1.4, .8, 0, 3.2, 2.2, .7),
 'root2': ([(-8.0, 1782.8), (-3, 1781.2), (3, 1781.4), (8.0, 1783.2)], .9, 1.1, .4, 0, 2.6, 1.8, .5),
 'nose1': ([(5.8, 1777.5), (10.5, 1772.5), (15.0, 1765.5)], 1.0, 1.1, .5, 0, 2.6, 1.8, .55),
 'nose2': ([(6.2, 1770.0), (11.5, 1764.5), (16.5, 1756.5)], .95, 1.1, .5, 0, 2.6, 1.8, .5),
 'nose3': ([(8.0, 1761.5), (12.5, 1756.0), (15.5, 1750.5)], .7, 1.0, .3, 0, 2.4, 1.6, .4),
 'wing': ([(11.5, 1749.5), (16.8, 1746.5), (20.2, 1740.5), (20.4, 1733.0), (17.0, 1726.5)], 1.7, 1.5, .9, -1, 3.0, 2.4, .7),
 'snarl': ([(18.0, 1751.5), (22.5, 1742), (27.5, 1728), (32.0, 1711), (34.8, 1693), (34.8, 1675), (32.0, 1658)], 2.6, 2.3, 2.2, 1, 5.2, 4.5, .85),
 'snarl in': ([(22.5, 1720), (26.0, 1707), (28.6, 1691), (28.9, 1679)], .8, 1.3, .3, 0, 3.0, 2.0, .35),
 'cheek': ([(33.0, 1746), (40.5, 1731), (45.6, 1712), (47.6, 1691), (46.4, 1671)], .8, 2.2, .7, 1, 4.8, 3.8, .3),
 'pouch': ([(23.0, 1771.5), (32.0, 1766.2), (43.0, 1764.6), (55.0, 1767.4), (65.0, 1773.0)], 1.2, 1.2, .6, 0, 2.8, 1.9, .6),
 'pouch2': ([(27.0, 1763.0), (37.0, 1758.0), (49.0, 1757.4), (59.0, 1760.4)], .6, 1.3, .3, 0, 2.8, 2.0, .3),
 'tear': ([(18.5, 1770.0), (23.5, 1760.5), (31.0, 1752.0), (38.5, 1746.5)], 1.2, 1.7, .5, 0, 3.6, 2.6, .5),
 'crow1': ([(64.0, 1788.5), (68.4, 1793.0), (71.4, 1799.5)], .9, 1.1, .4, 0, 2.6, 1.7, .5),
 'crow2': ([(65.5, 1784.0), (70.6, 1785.6), (76.0, 1788.9)], 1.1, 1.1, .5, 0, 2.6, 1.7, .6),
 'crow3': ([(65.5, 1779.0), (70.8, 1777.4), (76.4, 1777.0)], 1.1, 1.1, .5, 0, 2.6, 1.7, .6),
 'crow4': ([(64.0, 1774.5), (69.6, 1770.4), (75.0, 1766.2)], .9, 1.1, .4, 0, 2.6, 1.7, .5),
 'front': ([(7.0, 1820.0), (17.0, 1825.5), (29.0, 1826.5), (41.0, 1823.0)], .45, 1.7, .25, 0, 3.8, 2.8, .2),
 'lip2': ([(7.4, 1716.5), (8.2, 1703.5)], .45, .9, .2, 0, 1.9, 1.2, .4), 'lip4': ([(13.6, 1717.5), (16.4, 1701.0)], .5, .9, .2, 0, 1.9, 1.2, .4), 'lip5': ([(18.2, 1711.0), (20.4, 1698.0)], .4, .9, .2, 0, 1.9, 1.2, .35),
 'chin': ([(27.5, 1652.0), (24.5, 1642.0), (18.0, 1634.5)], 1.0, 1.5, .4, 0, 3.0, 2.2, .4)}
# broad forms: x, z, radius x, radius z, height (mm)
FORMS = [(12.8, 1801.5, 6.5, 6.0, 1.9), (31.0, 1739.0, 9.5, 9.0, 1.7), (14.5, 1709.5, 6.0, 5.5, 1.5), (16.3, 1737.0, 3.6, 5.0, 1.3), (0, 1799.5, 3.2, 8.0, -.8), (38, 1716, 7, 12, .8), (25, 1791, 5, 4, -.6)]
def polylines(T, seed=4):
    """the lines on the skin T (Tree): name, points, tangents, settings; his right side is a little different"""
    rng = np.random.default_rng(seed); o = []
    for n, (p, *q) in LINES.items():
        mid = p[0][0] < 0
        for s in ((1,) if mid else (1, -1)):
            a = np.array(p, float); u = np.linspace(0, 1, 500); a = spline(np.c_[a, np.zeros(len(a))], 500)[:, :2]; a = a + (0 if s > 0 else 1) * np.stack([.55 * np.sin(u * 5 + rng.uniform(0, 6)) + rng.normal(0, .25), .6 * np.sin(u * 4 + rng.uniform(0, 6)) + rng.normal(0, .4)], 1); a[:, 0] *= s
            org = np.c_[a[:, 0], np.full(len(a), -400.), a[:, 1]] / 1e3; t = T.ray(org, (0, 1, 0))[0]; ok = np.isfinite(t); c = org[ok] + np.array([0, 1, 0]) * t[ok][:, None]; c = smooth_line(c); o.append((n, s if not mid else 0, c, un(np.gradient(c, axis=0)), T.near(c)[4], q))
    return o
def smooth_line(c):
    for _ in range(60): c[1:-1] = .5 * c[1:-1] + .25 * (c[:-2] + c[2:])
    return c
def field(p, L_, reach=.014, broad=False):
    """height (m, along the normal), dark 0..1, light 0..1 at the points p"""
    h, dk, lt = np.zeros(len(p)), np.zeros(len(p)), np.zeros(len(p)); K = cKDTree(p)
    for n, s, c, t, nn, (dep, w, lift, side, off, bw, dark) in L_:
        if broad and w < 2: continue
        i = np.unique(np.concatenate([np.asarray(x, int) for x in K.query_ball_point(c[::12], reach)]).astype(int)) if len(c) else np.zeros(0, int)
        if not len(i): continue
        d, k = cKDTree(c).query(p[i]); u = k / (len(c) - 1); ta = ss(0, .22, u) * ss(1, .74, u); le = np.linalg.norm(np.diff(c, axis=0), axis=1).sum() * 1e3; ta = ta * (1 - .18 * ss(14, 40, le) * (1 + np.sin(u * le / 7.5 + 7 * dep + s))); q = p[i] - c[k]; sd = (np.cross(t[k], nn[k]) * q).sum(1); out = np.sign(np.cross(t[k], nn[k])[:, 0] * (s if s else 1)) if side else 1; sd = sd * out * (side if side else 1); w_, b_ = w / 1e3, bw / 1e3
        cut = np.exp(-(d / w_) ** 2) * ta; r = np.exp(-(((sd if side else d) - off / 1e3) / b_) ** 2) * np.exp(-(np.maximum(d - off / 1e3, 0) / b_) ** 2) * ta; h[i] += (-dep * cut * (.5 if broad else 1) + lift * r) / 1e3; dk[i] = np.maximum(dk[i], dark * np.exp(-(d / (.62 * w_)) ** 2) * ta); dk[i] = np.maximum(dk[i], .33 * dark * np.exp(-(d / (1.7 * w_)) ** 2) * ta); lt[i] = np.maximum(lt[i], min(1., .6 * lift) * r)
    for x, z, rx, rz, a in FORMS:
        for s in ((1, -1) if x else (1,)): e = ((p[:, 0] * 1e3 - s * x) / rx) ** 2 + ((p[:, 2] * 1e3 - z) / rz) ** 2; h += a / 1e3 * np.exp(-e) * ss(-.145, -.160, p[:, 1])
    return h, dk, lt
def pits(p, n):
    """1 inside the nostrils: on the underside of the nose"""
    o = np.zeros(len(p))
    for s in (1, -1): e = ((p[:, 0] * 1e3 - s * 9.6) / 3.6) ** 2 + ((p[:, 2] * 1e3 - 1728.5) / 3.8) ** 2; o = np.maximum(o, ss(1.25, .45, e) * ss(-.15, -.55, n[:, 2]) * ss(-.150, -.165, p[:, 1]))
    return o
def finer(v, f, inside, lim, passes=6):
    """splits the edges longer than lim (metres) between vertices with inside(v), with their neighbours on both sides, so that nothing gapes; the points in between follow the curve of the normals"""
    for _ in range(passes):
        e = np.sort(np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2), 1); u, ix = np.unique(e, axis=0, return_inverse=True); ix = ix.reshape(-1, 3); q = v[u[:, 1]] - v[u[:, 0]]; m = (np.linalg.norm(q, axis=1) > lim) & inside(v)[u].all(1)
        if not m.any(): break
        n = vnorm(v, f); na, nb = n[u[m, 0]], n[u[m, 1]]; q = q[m]; cu = ((q * nb).sum(1)[:, None] * nb - (q * na).sum(1)[:, None] * na) / 8 * ((na * nb).sum(1) > .5)[:, None]; new = np.full(len(u), -1); new[m] = np.arange(m.sum()) + len(v); v = np.vstack([v, (v[u[m, 0]] + v[u[m, 1]]) / 2 + cu]); M = new[ix]; c = (M >= 0).sum(1); o = [f[c == 0]]
        a = np.flatnonzero(c == 3); A, B = f[a], M[a]; o += [np.c_[A[:, 0], B[:, 0], B[:, 2]], np.c_[B[:, 0], A[:, 1], B[:, 1]], np.c_[B[:, 2], B[:, 1], A[:, 2]], B]
        for s in range(3):
            r = [(s + k) % 3 for k in range(3)]; a = np.flatnonzero((c == 1) & (M[:, s] >= 0)); A, B = f[a][:, r], M[a][:, r]; o += [np.c_[A[:, 0], B[:, 0], A[:, 2]], np.c_[B[:, 0], A[:, 1], A[:, 2]]]
            a = np.flatnonzero((c == 2) & (M[:, s] < 0)); A, B = f[a][:, r], M[a][:, r]; o += [np.c_[B[:, 1], A[:, 2], B[:, 2]], np.c_[A[:, 0], A[:, 1], B[:, 1]], np.c_[A[:, 0], B[:, 1], B[:, 2]]]      # edge s stays whole
        f = np.concatenate(o)
    return v, f
if __name__ == '__main__':      # detailed skin with ears and expression -> work/frozen/skinface.npz; "ear": builds the ears again first
    import time, ear
    z = np.load(P / 'work/frozen/skinlid.npz'); v0, f0 = z['Skin|v'].astype(float), tri(z['Skin|f']); K_ = P / 'work/tmp/r4/skin_ear.npz'; t0 = time.time(); say = lambda s: print(s, round(time.time() - t0, 1), 's', flush=True)
    if 'ear' in sys.argv or not K_.exists(): v, f, n0, _ = ear.build(v0, f0); np.savez(K_, **{'Skin|v': v, 'Skin|f': f})
    z = np.load(K_); v, f = z['Skin|v'], z['Skin|f']; L_ = polylines(Tree(v0, f0)); say('lines')
    v, f = finer(v, f, lambda p: (p[:, 1] < -.118) & (p[:, 2] > 1.625) & (p[:, 2] < 1.845) & (np.abs(p[:, 0]) < .084), .00075); say('finer %d' % len(f))
    n = vnorm(v, f); use = np.flatnonzero((np.abs(v[:, 0]) < .086) & (v[:, 1] < -.112) & (n[:, 1] < .35) & (v[:, 2] > 1.61)); h, dk, lt = field(v[use], L_); pit = pits(v[use], n[use]); v[use] += n[use] * (h - .0022 * pit)[:, None]; say('field')
    np.savez(P / 'work/frozen/skinface.npz', **{'Skin|v': v, 'Skin|f': f}); print('skinface', len(f), 'height mm', h.min() * 1e3, h.max() * 1e3)
