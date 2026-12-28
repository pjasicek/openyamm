"""The opening of the one eye in the game mesh, by hand instead of by the reducer: a pouch ring, a fold ring and a rim ring lie exactly on the detailed lids, a last one goes in behind the rim, so that the ball meets the lids in a clean almond. whole(rv, rf, S)."""
from geo import *
from limb import border
EJ = json.loads((P / 'work/eye.json').read_text()); EC, RE = np.array(EJ['c']), EJ['r']; NR = 22
def whole(rv, rf, S):
    sv, sf = S.p['Skin'][0], tri(S.p['Skin'][1]); ev, ef = S.p['Eye'][0], tri(S.p['Eye'][1]); ts, te = Tree(sv, sf), Tree(ev, ef); fw = np.array([0, 1., 0])
    def hit(T, x, z): o = np.c_[x, np.full(len(x), -.60), z]; return T.ray(o, fw, .8)[0]
    g = np.arange(-.062, .0621, .0005); X, Z = np.meshgrid(g + 1.1e-4, g * .6 + EC[2]); a, b = hit(ts, X.ravel(), Z.ravel()), hit(te, X.ravel(), Z.ravel()); see = (np.isfinite(b) & (b < np.where(np.isfinite(a), a, 9))).reshape(X.shape)
    from scipy import ndimage
    lb, _ = ndimage.label(see); big = np.argmax(np.bincount(lb.ravel())[1:]) + 1; m = lb == big; hw = np.ptp(X[m]) / 2; xc = (X[m].min() + X[m].max()) / 2; pts = np.c_[X[m], Z[m]]; h_ = NR // 2 + 1; xs = xc + hw * -np.cos(np.linspace(.10, math.pi - .10, h_)) * .995
    near = lambda x: pts[np.abs(pts[:, 0] - x) < .0011][:, 1]; up = np.array([near(x).max() for x in xs]) + .0003; lo = np.array([near(x).min() for x in xs]) - .0003; fit = lambda y: np.polyval(np.polyfit(xs, y, 6), xs); up, lo = .5 * up + .5 * fit(up), .5 * lo + .5 * fit(lo); up[[0, -1]] = lo[[0, -1]] = (up + lo)[[0, -1]] / 2
    ring = np.r_[np.c_[xs, up], np.c_[xs, lo][-2:0:-1]]; cc_ = ring.mean(0); t_ = np.roll(ring, -1, 0) - np.roll(ring, 1, 0); out = un(np.c_[t_[:, 1], -t_[:, 0]]); out = out if (out * (ring - cc_)).sum() > 0 else -out; print('eye opening mm wide', round(2e3 * hw, 1), 'high', round(1e3 * (up - lo).max(), 1))
    def on(q):                                                     # both sides alike, and no jumps from one crease to the next
        t = (hit(ts, np.abs(q[:, 0]) + 1.3e-4, q[:, 1]) + hit(ts, -np.abs(q[:, 0]) - 1.3e-4, q[:, 1])) / 2; t = .5 * t + .25 * (np.roll(t, 1) + np.roll(t, -1)); return np.c_[q[:, 0], -.60 + t, q[:, 1]]
    ins_ = lambda q: np.nan_to_num(-.60 + hit(te, q[:, 0], q[:, 1]), nan=9.) - .0008
    rim = on(ring + out * .0014); rim = np.c_[ring[:, 0] + out[:, 0] * .0004, np.minimum(rim[:, 1], ins_(ring)), ring[:, 1] + out[:, 1] * .0004]
    upn = ss(-.002, .004, ring[:, 1] - cc_[1]); fold = on(ring + out * (.0075 + .0010 * upn)[:, None]); edge = on(ring + out * .0024); pouch = on(ring + out * (.0165 + .0020 * upn)[:, None]); ins = np.c_[ring + out * .0040, rim[:, 1] + .0085][:, [0, 2, 1]]; ang = np.unwrap(np.arctan2(*(ring - cc_).T[::-1])); B_ = ring + out * .0195
    sc = np.array([1, 2.4]); pol = lambda p: (np.arctan2((p[..., 1] - cc_[1]) * sc[1], p[..., 0] - cc_[0]), np.linalg.norm((p - cc_) * sc, axis=-1)); ba, br = pol(B_); o_ = np.argsort(ba); ba, br = ba[o_], br[o_]
    def inside(p): t, l = pol(p); return l < np.interp(t, ba, br, period=2 * math.pi)
    w = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6; q = np.einsum('kc,ncd->nkd', w, rv[rf][:, :, [0, 2]]); bad = inside(q).any(1) & (rv[rf][:, :, 1].mean(1) < EC[1] + .02); keep = rf[~bad]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = edges(keep); lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(rv), len(rv))), directed=False)[1]; keep = keep[lab[keep[:, 0]] == np.bincount(lab[keep[:, 0]]).argmax()]
    L = [np.array(l) for l in border(keep)]; l = [x for x in L if np.abs(rv[x][:, [0, 2]] - cc_).max() < .11 and rv[x][:, 1].mean() < -.10 and rv[x][:, 2].mean() > 1.6]; assert len(l) == 1, [len(x) for x in L]; l = l[0][::-1]
    n = len(rv); R = [pouch, fold, edge, rim, ins]; v = np.vstack([rv, *R]); f = [keep]; A = lambda p: np.unwrap(pol(p)[0]); sg = np.sign(np.sum(np.diff(A(rv[l][:, [0, 2]])))); sr = np.sign(np.sum(np.diff(A(ring)))); ids = [n + k * NR + (np.arange(NR) if sg == sr else np.arange(NR)[::-1]) for k in range(5)]
    v2 = v.copy(); v2[:, 2] = cc_[1] + (v[:, 2] - cc_[1]) * sc[1]; f.append(zip_(v2, l, ids[0], cc_, sg)); f += [np.array([t for i in range(NR) for t in ((a[i], a[(i + 1) % NR], b[(i + 1) % NR]), (a[i], b[(i + 1) % NR], b[i]))]) for a, b in zip(ids[:-1], ids[1:])]; f = np.vstack(f); u = np.unique(f); mp = np.full(len(v), -1); mp[u] = np.arange(len(u)); print('eye: faces', len(rf), '->', len(f), 'outer loop', len(l)); return v[u], mp[f]
def zip_(v, a, b, c, sg):
    """triangles between two closed rings that run the same way round: the strip with the shortest struts in which no triangle turns over in the view from the front"""
    X2 = lambda p, r: float(p[0] * r[1] - p[1] * r[0]); a, b = np.array(a), np.array(b); na, nb = len(a), len(b); q = v[:, [0, 2]]; s_ = np.sign(sum(X2(q[a[k - 1]] - c, q[a[k]] - c) for k in range(na))); D = lambda x, y: float(np.linalg.norm(v[x] - v[y]))
    def cost(t): x, y, z = q[list(t)]; ar = s_ * X2(y - x, z - x); l = max(D(t[0], t[1]), D(t[1], t[2]), D(t[2], t[0])); return D(t[0], t[2]) + (0 if ar > .06 * l * l else .02 if ar > 0 else 1. + 1e3 * abs(ar))
    best = None; k0 = int(np.argmin(np.linalg.norm(v[a][:, None] - v[b][None], axis=2).min(1))); a = np.roll(a, -k0)
    for j0 in np.argsort(np.linalg.norm(v[b] - v[a[0]], axis=1)):
        B = np.roll(b, -j0); C = np.full((na + 1, nb + 1), np.inf); W_ = np.zeros((na + 1, nb + 1), int); C[0, 0] = 0
        for i in range(na + 1):
            for j in range(nb + 1):
                if i < na and C[i, j] + (x := cost((a[i], a[(i + 1) % na], B[j % nb]))) < C[i + 1, j]: C[i + 1, j] = C[i, j] + x; W_[i + 1, j] = 1
                if j < nb and C[i, j] + (x := cost((a[i % na], B[(j + 1) % nb], B[j]))) < C[i, j + 1]: C[i, j + 1] = C[i, j] + x; W_[i, j + 1] = 2
        if best is None or C[-1, -1] < best[0]: best = (C[-1, -1], B, W_)
    _, B, W_ = best; i, j = na, nb; F = []
    while i or j:
        if W_[i, j] == 1: i -= 1; F.append((a[i], a[(i + 1) % na], B[j % nb]))
        else: j -= 1; F.append((a[i % na], B[(j + 1) % nb], B[j]))
    print('ring closed, cost', round(best[0], 3), 'turned over', int(best[0])); return np.array(F[::-1])
