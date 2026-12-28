"""earlow.py: the new ears for a game mesh, drawn row by row (edge collapse closes the hollow and folds the rim over). swap(x, t, head, level): takes the old leaf out of the mesh (faces of head that touch ear.CROP + REACH in the side view), keeps the ring of vertices round the hole and sews in three sheets: the front of the ear with the cheek before it, the back of the ear, the skull behind it. Places lie on the detailed skin (work/tmp/r4/skin_ear.npz), edges are flipped and heights fitted to it. Ring and all other vertices stay."""
import sys
from geo import *
import ear
from scipy.spatial import cKDTree
SRC = P / 'work/tmp/r4/skin_ear.npz'; ED = cKDTree(np.concatenate([np.linspace(a, b, 60) for a, b in zip(ear.CROP, np.roll(ear.CROP, -1, 0))])); CP = Poly(ear.CROP); S_ = .25; Y0, Z0 = -160., 1695.; NY, NZ = 440, 740
# y, z in mm from the side: E outline from the front root over the tip to the lobe, A line behind the ear where it leaves the head, K crest of the rim, D foot of the rim, I the inside (fold, hollows, flap, lobe), C cheek before the ear, B back of the ear, S skull behind it
T0, B0 = (-116.0, 1791.0), (-117.5, 1731.0)
ROWS = {0: dict(E=[(-111.6, 1808), (-105.0, 1826.5), (-97.6, 1841.0), (-91.7, 1848.2), (-87.4, 1837), (-83.9, 1819.5), (-81.4, 1802), (-80.7, 1784), (-81.8, 1767), (-85.2, 1751.5), (-91.2, 1737.5), (-99.5, 1728.3), (-109, 1725.6)],
    A=[(-109.5, 1792.5), (-101.5, 1788), (-102.5, 1773.5), (-98.0, 1761), (-105.8, 1745.5), (-108.5, 1733.0)],
    K=[(-112.6, 1787), (-109.3, 1803), (-103.3, 1820), (-96.2, 1836.5), (-91.8, 1843.5), (-88.2, 1829), (-85.2, 1811), (-83.6, 1791), (-84.2, 1772), (-87.6, 1756), (-93.2, 1743), (-101.0, 1734)],
    D=[(-108.0, 1789), (-106.8, 1797), (-105.0, 1806), (-100.0, 1819), (-94.6, 1832), (-91.6, 1818), (-89.6, 1804), (-88.1, 1790), (-87.7, 1777), (-88.9, 1764.5), (-94.0, 1751.5)],
    I=[(-99.5, 1806), (-94.6, 1808), (-96.6, 1797), (-93.6, 1787), (-92.6, 1775), (-93.6, 1762.5), (-97.2, 1751.5), (-102.5, 1746.0), (-99.0, 1789), (-97.4, 1779), (-106.0, 1784), (-105.0, 1773.5), (-109.5, 1770.0), (-98.0, 1763), (-101.0, 1756), (-109.6, 1763.0), (-108.9, 1757.5), (-110.2, 1752.2), (-107.0, 1763.5), (-106.2, 1757.5), (-107.4, 1751.2), (-113.4, 1766.0), (-114.0, 1758.0), (-115.2, 1783.0), (-115.2, 1774.0), (-108.0, 1746.0), (-106, 1735.5), (-114.0, 1744), (-113.0, 1735), (-112.0, 1777)], C=[(-120.5, 1782), (-120.5, 1767), (-120.5, 1750), (-123, 1734), (-128, 1757), (-121.5, 1720)], B=[(-93, 1822), (-90, 1797), (-91, 1770), (-97, 1744)], S=[(-107, 1814), (-92, 1826), (-90, 1795), (-90, 1765), (-97, 1738), (-108, 1722)]),
 1: dict(E=[(-108.8, 1816.5), (-98.5, 1839.5), (-91.7, 1848.2), (-85.2, 1827), (-81.0, 1797), (-82.4, 1764), (-91.2, 1737.5), (-104, 1726.4)], A=[(-101.5, 1789), (-99.0, 1765), (-107.0, 1740)], K=[(-111.4, 1794), (-103.3, 1820), (-92.0, 1842.5), (-86.0, 1816), (-83.6, 1787), (-88.0, 1755), (-99.5, 1735)], D=[(-105.4, 1797), (-97.0, 1826), (-89.0, 1799), (-88.3, 1770)], I=[(-93.0, 1779), (-97.0, 1753), (-102.5, 1777), (-104.6, 1756), (-113.0, 1760), (-108, 1739)], C=[(-121, 1758)], B=[], S=[(-97, 1800)]),
 2: dict(E=[(-106.5, 1822.5), (-91.7, 1848.2), (-81.6, 1804), (-83.4, 1757), (-101, 1727.6)], A=[(-101.0, 1775)], K=[(-108.4, 1802), (-91.5, 1836), (-85.0, 1786), (-95.0, 1740)], D=[], I=[(-99.5, 1788), (-103.8, 1757)], C=[], B=[], S=[]),
 3: dict(E=[(-91.7, 1848.2), (-80.8, 1790), (-96, 1731)], A=[], K=[], D=[], I=[(-101.0, 1775)], C=[], B=[], S=[])}
def sdist(yz): return np.where(CP.has(yz), -1, 1) * ED.query(yz)[0]
def loops(f):
    """border loops of the triangles, in the direction of the faces"""
    e = {(int(a), int(b)) for q in f for a, b in ((q[0], q[1]), (q[1], q[2]), (q[2], q[0]))}; nx = {a: b for a, b in e if (b, a) not in e}; o = []
    while nx:
        a = next(iter(nx)); l = [a]; b = nx.pop(a)
        while b != a: l.append(b); b = nx.pop(b)
        o.append(l)
    return o
def touch(x, t):
    """least distance of each face to the ear in the side view"""
    b = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]) / 8.; return sdist(np.einsum('sk,fkc->fsc', b, x[t][:, :, 1:]).reshape(-1, 2)).reshape(len(t), -1).min(1)
_M = {}; COUNT = []; LAST = None      # COUNT: triangles of front, back, skull per ear
def maps():
    """distance x (mm) of the detailed skin over y, z: front (first surface from his left), back of the ear, skull behind it (nan where the ear is grown on)"""
    if _M: return _M
    z = np.load(SRC); v, f = z['Skin|v'], z['Skin|f']; c = v[f].mean(1); k = (c[:, 0] > .03) & (c[:, 2] > 1.68) & (c[:, 2] < 1.90); T = Tree(v, f[k]); y, zz = Y0 + S_ * (np.arange(NY) + .5) + .003, Z0 + S_ * (np.arange(NZ) + .5) + .003; Y, Z = np.meshgrid(y, zz); o = np.c_[np.full(Y.size, 300.), Y.ravel(), Z.ravel()] / 1e3; h = []
    for _ in range(4): t, i, _ = T.ray(o, np.array([-1., 0, 0])); q = np.where(i >= 0, o[:, 0] - t, np.nan); h.append(q.reshape(Y.shape) * 1e3); o = np.c_[np.nan_to_num(q) - 2e-5, o[:, 1:]]
    fr, b1, s1, s2 = h[0], h[1], h[2], h[3]; ea = Poly(spline(np.vstack([ear.OUT, ear.OUT[:1]]), 400) * 1e3).has(np.c_[Y.ravel(), Z.ravel()]).reshape(Y.shape); s1[~ea] = np.nan; sk = np.where(ea, s1, fr); _M.update(front=fr, back=np.where(np.isfinite(s1), b1, np.nan), skull=sk, Y=Y, Z=Z); return _M
def look_up(m, p):
    k = np.isfinite(m); M = maps(); t = _M.setdefault(('t', id(m)), (cKDTree(np.c_[M['Y'][k], M['Z'][k]]), m[k])); d, i = t[0].query(p, k=4); return (t[1][i] / (d + .02)).sum(1) / (1 / (d + .02)).sum(1)
def area(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
def clip(poly, q):
    """triangles of a polygon (indices into q, against the clock)"""
    l = list(poly); o = []
    while len(l) > 3:
        best = None
        for i in range(len(l)):
            a, b, c = l[i - 1], l[i], l[(i + 1) % len(l)]; A = area(q[a], q[b], q[c])
            if A <= 1e-6 or any(min(area(q[a], q[b], q[p]), area(q[b], q[c], q[p]), area(q[c], q[a], q[p])) > -1e-9 for p in l if p not in (a, b, c)): continue
            s = A / max(np.sum((q[a] - q[b]) ** 2), np.sum((q[b] - q[c]) ** 2), np.sum((q[c] - q[a]) ** 2))
            if best is None or s > best[0]: best = (s, i, (a, b, c))
        assert best, 'polygon folds'; o.append(best[2]); l.pop(best[1])
    return o + [tuple(l)]
def sheet(poly, inner, q, m, X, fixed, rounds=6, keep=0):
    """triangles over the polygon with the inner points; heights X (mm) of the points that are not fixed fitted to the map m"""
    t = clip(poly, q)
    for p in inner:
        k = [i for i, (a, b, c) in enumerate(t) if min(area(q[a], q[b], q[p]), area(q[b], q[c], q[p]), area(q[c], q[a], q[p])) > 0]
        if not k: print('   point outside', q[p].round(1)); continue
        a, b, c = t.pop(k[0]); t += [(a, b, p), (b, c, p), (c, a, p)]
    B = np.array([(i + 1 / 3, j + 1 / 3) for i in range(8) for j in range(8 - i)]) / 8.; B = np.c_[1 - B.sum(1), B]
    def err(a, b, c):
        A = area(q[a], q[b], q[c])
        if A <= 1e-4: return 1e9
        p = B @ np.array([q[a], q[b], q[c]]); i, j = ((p[:, 1] - Z0) / S_).astype(int).clip(0, NZ - 1), ((p[:, 0] - Y0) / S_).astype(int).clip(0, NY - 1); h = m[i, j]; ok = np.isfinite(h); e = B @ X[[a, b, c]] - h; l = max(np.sum((q[a] - q[b]) ** 2), np.sum((q[b] - q[c]) ** 2), np.sum((q[c] - q[a]) ** 2)); thin = max(0, .12 - A / l) * 40
        return A * ((np.minimum(np.abs(e[ok]), 6) ** 2).sum() / max(len(p), 1) + thin)
    def flips(cost, n=40):
        for _ in range(n):
            e = {}; [e.setdefault(frozenset((T[i], T[(i + 1) % 3])), []).append(k) for k, T in enumerate(t) for i in range(3)]; done, ch = set(), 0
            for ed, k in e.items():
                if len(k) != 2 or done & set(k): continue
                a, b = ed; T1, T2 = t[k[0]], t[k[1]]; i = [j for j in range(3) if T1[j] not in ed][0]; c, a, b = T1[i], T1[(i + 1) % 3], T1[(i + 2) % 3]; d = [x for x in T2 if x not in ed][0]
                if frozenset((c, d)) in e or area(q[a], q[d], q[c]) < 1e-3 or area(q[d], q[b], q[c]) < 1e-3: continue
                if cost(a, d, c) + cost(d, b, c) < cost(*T1) + cost(*T2) - 1e-6: t[k[0]], t[k[1]] = (a, d, c), (d, b, c); done |= set(k); ch += 1
            if not ch: break
    flips(lambda a, b, c: 1 / max(area(q[a], q[b], q[c]) / (np.sum((q[a] - q[b]) ** 2) + np.sum((q[b] - q[c]) ** 2) + np.sum((q[c] - q[a]) ** 2)), 1e-9)); g = np.linspace(0, 1, 5)
    for _ in range(rounds):
        flips(err); us = np.unique(t); fr = [u for u in us if not fixed[u]]
        if not fr: break
        ix = {u: i for i, u in enumerate(fr)}; R, y = [], []
        for T in t:
            p = B @ q[list(T)]; w = np.sqrt(max(area(*q[list(T)]), 0) / len(B)); i, j = ((p[:, 1] - Z0) / S_).astype(int).clip(0, NZ - 1), ((p[:, 0] - Y0) / S_).astype(int).clip(0, NY - 1); h = m[i, j]
            for s in np.flatnonzero(np.isfinite(h)): r = np.zeros(len(fr)); c = h[s]; [r.__setitem__(ix[u], w * B[s, z]) if u in ix else None for z, u in enumerate(T)]; c -= sum(B[s, z] * X[u] for z, u in enumerate(T) if u not in ix); R.append(r); y.append(w * c)
        for u in fr: r = np.zeros(len(fr)); r[ix[u]] = 2.2; R.append(r); y.append(2.2 * X0[u])
        X[fr] = np.linalg.lstsq(np.array(R), np.array(y), rcond=None)[0]; X[fr] = np.clip(X[fr], X0[fr] - 1.2, X0[fr] + 1.0)
    return t
X0 = None
def sew(ring, level):
    """ring (k,3) in metres on his left side, running as the border of the new faces; new vertices and faces (ring = 0..k-1)"""
    global X0
    M = maps(); C_ = ROWS[level]; r = ring * 1e3; n = len(r); pts = [tuple(p) for p in r[:, 1:]]; X = list(r[:, 0]); fixed = [True] * n; ix = {}
    def add(name, P_, hx, fx=False): ix[name] = list(range(len(pts), len(pts) + len(P_))); pts.extend(P_); X.extend(np.atleast_1d(hx)); fixed.extend([fx] * len(P_))
    fr, ba, sk = M['front'], M['back'], M['skull']; add('T', [T0], look_up(fr, np.array([T0])) - .6, True); add('B0', [B0], look_up(fr, np.array([B0])) - .6, True); E = np.array(C_['E'], float); ce = np.array([-98., 1787.]); E_ = E + 1.1 * un(ce + (0, 1) * (E - ce) * .8 - E); add('E', C_['E'], .5 * (look_up(fr, E_) + look_up(ba, E_)), True)
    for k, m in (('A', sk), ('K', fr), ('D', fr), ('I', fr), ('C', fr), ('B', ba), ('S', sk)):
        if C_[k]: add(k, C_[k], look_up(m, np.array(C_[k], float)), k == 'A')
        else: ix[k] = []
    q = np.array(pts); X = np.array(X, float); X0 = X.copy(); fixed = np.array(fixed); a = int(np.argmin(np.linalg.norm(q[:n] - (-121, 1804), axis=1))); b = int(np.argmin(np.linalg.norm(q[:n] - (-124, 1707), axis=1))); t0, b0 = ix['T'][0], ix['B0'][0]
    way = lambda i, j: [(i + k) % n for k in range((j - i) % n + 1)]; ccw = sum(area((0, 0), q[i], q[(i + 1) % n]) for i in range(n)) > 0; assert ccw, 'the ring runs the wrong way'
    # against the clock in the side view with y to the right: down the front, along the bottom, up the back
    front = [t0] + way(a, b) + [b0] + ix['E'][::-1]; back = [t0] + ix['A'] + [b0] + ix['E'][::-1]; skull = way(b, a) + [t0] + ix['A'] + [b0]
    global LAST; f = sheet(front, ix['K'] + ix['D'] + ix['I'] + ix['C'], q, fr, X, fixed); g = sheet(back, ix['B'], q, ba, X, fixed); s = sheet(skull, ix['S'], q, sk, X, fixed)
    # the hollow must not come through the back of the ear
    def at_(ts, p):
        o = np.full(len(p), np.nan)
        for T_ in ts:
            a_, b_, c_ = q[list(T_)]; A = area(a_, b_, c_)
            if A < 1e-6: continue
            w = np.stack([area(b_, c_, p.T), area(c_, a_, p.T), area(a_, b_, p.T)], 1) / A; k = (w >= -1e-6).all(1); o[k] = w[k] @ X[list(T_)]
        return o
    uni = np.linspace(0, 1, 7); bc = np.array([(i, j, 1 - i - j) for i in uni for j in uni if i + j <= 1.0001]); low = 0
    for _ in range(60):
        ch = 0
        for T_ in f:
            T_ = list(T_); d = at_(g, bc @ q[T_]); need = d + 1.1 * np.minimum(1, .15 + 2 * bc.min(1) + (~fixed[T_]).mean()) - bc @ X[T_]; need = np.where(np.isfinite(need), need, 0); j = need.argmax(); fr_ = ~fixed[T_]
            if need[j] > .02 and (bc[j] * fr_).sum() > .15: X[np.array(T_)[fr_]] += need[j] * bc[j][fr_] / (bc[j][fr_] ** 2).sum(); ch += 1; low = max(low, need[j])
        if not ch: break
    print('   hollow lifted by at most mm', round(low, 2), 'left', ch)
    t = np.array([list(k) for k in f] + [[k[0], k[2], k[1]] for k in g] + [list(k) for k in s]); v = np.c_[X, q] / 1e3; LAST = (q, X, fixed, n); COUNT.append((len(f), len(g), len(s))); print('   front', len(f), 'back', len(g), 'skull', len(s)); return v[n:], t
def swap(x, t, head, level, reach=.0055):
    """returns: faces to take out (mask), new vertices, new faces (indices into the old vertices and then the new ones), and for each new vertex an old one of the ring (for weights)"""
    key = np.unique(np.round(x * 2e4).astype(int), axis=0, return_inverse=True)[1].ravel(); d = touch(x, t); c = x[t].mean(1); gone = np.zeros(len(t), bool); nv, nt, near = [], [], []; base = len(x)
    for s in (1, -1):
        k = head & (d < reach) & (c[:, 0] * s > .055); g = key[t[k]]; l = loops(g); assert len(l) == 1, [len(a) for a in l]; first = {}; [first.setdefault(int(a), int(b)) for a, b in zip(g.ravel(), t[k].ravel())]; ring = [first[a] for a in l[0]]; ring = ring if s > 0 else ring[::-1]; r = x[ring] * [s, 1, 1]
        q, f = sew(r, level); idx = np.array(ring + list(range(base, base + len(q)))); f = idx[f]; nv.append(q * [s, 1, 1]); nt.append(f if s > 0 else f[:, ::-1]); near += [ring[j] for j in cKDTree(r).query(q)[1]]; base += len(q); gone |= k; print('ear', s, 'out', int(k.sum()), 'ring', len(ring), 'in', len(f))
    return gone, np.vstack(nv), np.vstack(nt), np.array(near)
if __name__ == '__main__':
    q = np.load(P / 'work/tmp/r4/before/work/frozen/geo_Head.npz'); r = np.load(P / 'work/tmp/r4/before/work/frozen/rig.npz'); x, t = r['v'], q['f']; hd = q['lab'].astype(str) == 'Head'; g, nv, nt, _ = swap(x, t, hd, int(sys.argv[1])); X = np.vstack([x, nv]); F = np.vstack([t[~g], nt]); np.savez(P / 'work/tmp/r4/lowtry.npz', v=X, f=F, new=np.arange(len(F)) >= (~g).sum())
    import headpv; from PIL import Image
    T = Tree(X, F); k = np.unique(np.round(X * 2e4).astype(int), axis=0, return_inverse=True)[1].ravel(); vn = np.zeros((k.max() + 1, 3)); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); [np.add.at(vn, k[F[:, i]], fn) for i in range(3)]; vn = un(vn)[k]; N = vn[F] if 'smooth' in sys.argv else np.repeat(T.fn[:, None], 3, 1)
    ims = [headpv.shot(X, F, T, N, v, 600) for v in ((-90, 0, 0, 1.787, .072), (-42, 0, -.075, 1.787, .072), (0, 0, -.095, 1.787, .072), (-150, 5, -.03, 1.787, .072))]; Image.fromarray((np.concatenate(ims, 1) * 255).astype('u1')).save(P / 'work/tmp/r4/v2.png')
