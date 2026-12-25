"""The opening of the eye in the game mesh, by hand instead of by the reducer: a fold ring and a rim ring lie exactly on the detailed lids, a third goes in behind the rim, so that the ball meets the lids in a clean almond. half(rv, rf, S) for the half with x > 0."""
from geo import *
from limb import border
NR = 14
def half(rv, rf, S):
    sv, sf = S.p['Skin'][0], tri(S.p['Skin'][1]); ev, ef = S.p['Eye.L'][0], tri(S.p['Eye.L'][1]); ts, te = Tree(sv, sf), Tree(ev, ef); fw = np.array([0, 1., 0])
    def hit(T, x, z): o = np.c_[x, np.full(len(x), -.30), z]; t = T.ray(o, fw, .5)[0]; return t
    g = np.arange(-.016, .0161, .0002); X, Z = np.meshgrid(g + .0302, g * .8 + 1.5825); a, b = hit(ts, X.ravel(), Z.ravel()), hit(te, X.ravel(), Z.ravel()); see = (np.isfinite(b) & (b < np.where(np.isfinite(a), a, 9))).reshape(X.shape)
    from scipy import ndimage
    lb, _ = ndimage.label(see); big = np.argmax(np.bincount(lb.ravel())[1:]) + 1; m = lb == big; c = np.array([(X[m].min() + X[m].max()) / 2, Z[m].mean()]); hw = np.ptp(X[m]) / 2
    pts = np.c_[X[m], Z[m]]; cor = [pts[pts[:, 0].argmin()], pts[pts[:, 0].argmax()]]; xs = c[0] + hw * np.array([-.99, -.80, -.50, -.17, .17, .50, .80, .97])
    up = np.array([pts[np.abs(pts[:, 0] - x) < .0006][:, 1].max() for x in xs]); lo = np.array([pts[np.abs(pts[:, 0] - x) < .0006][:, 1].min() for x in xs]); raw = (up.copy(), lo.copy()); fit = lambda y: np.polyval(np.polyfit(xs[1:-1], y[1:-1], 2), xs); up, lo = .35 * up + .65 * fit(up), .35 * lo + .65 * fit(lo); up[[0, -1]] = lo[[0, -1]] = (up + lo)[[0, -1]] / 2
    raw[0][[0, -1]] = raw[1][[0, -1]] = up[[0, -1]]; R0 = np.r_[np.c_[xs, raw[0]], np.c_[xs, raw[1]][-2:0:-1]]; ring = np.r_[np.c_[xs, up], np.c_[xs, lo][-2:0:-1]]; cc_ = ring.mean(0); out = un(ring - cc_); print('eye opening mm wide', round(2e3 * hw, 1), 'high', round(1e3 * (up - lo).max(), 1))
    def on(q):
        t = hit(ts, q[:, 0], q[:, 1]); return np.c_[q[:, 0], -.30 + t, q[:, 1]]
    fr = lambda q0, q1: np.c_[q1[:, 0], np.minimum(on(q0)[:, 1], np.nan_to_num(-.3 + hit(te, q1[:, 0], q1[:, 1]), nan=9.) - .0007), q1[:, 1]]      # depth from the real lid, outline smoothed, always before the ball
    rim = fr(R0 + out * .0009, ring + out * .0004); fold = on(ring + out * np.where(ring[:, 1] > cc_[1], .0042, .0036)[:, None]); ins = np.c_[ring + out * .0022, rim[:, 1] + .0055][:, [0, 2, 1]]; ang = np.unwrap(np.arctan2(*(ring - cc_).T[::-1]))
    B_ = ring + out * .0048; ba = np.arctan2(*(B_ - cc_).T[::-1]); o_ = np.argsort(ba); ba, br = ba[o_], np.linalg.norm(B_ - cc_, axis=1)[o_]; inside = lambda p: np.linalg.norm(p - cc_, axis=-1) < np.interp(np.arctan2(p[..., 1] - cc_[1], p[..., 0] - cc_[0]), ba, br, period=2 * math.pi)
    w = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6; q = np.einsum('kc,ncd->nkd', w, rv[rf][:, :, [0, 2]]); bad = inside(q).any(1) & (rv[rf][:, :, 1].mean(1) < -.075); keep = rf[~bad]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = edges(keep); lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(rv), len(rv))), directed=False)[1]; keep = keep[lab[keep[:, 0]] == np.bincount(lab[keep[:, 0]]).argmax()]
    L = [np.array(l) for l in border(keep)]; l = [x for x in L if np.linalg.norm(rv[x][:, [0, 2]] - cc_, axis=1).max() < .03 and rv[x][:, 1].mean() < -.08]; assert len(l) == 1, [len(x) for x in L]; l = l[0][::-1]      # turned: the new faces run the other way
    n = len(rv); R = [fold, rim, ins]; v = np.vstack([rv, *R]); f = [keep]; sg = np.sign(np.sum(np.diff(np.unwrap(np.arctan2(*(rv[l][:, [0, 2]] - cc_).T[::-1]))))); ids = [n + k * NR + (np.arange(NR) if sg * np.sum(np.diff(np.unwrap(np.arctan2(*(ring - cc_).T[::-1])))) > 0 else np.arange(NR)[::-1]) for k in range(3)]
    f.append(zip_(v, l, ids[0], cc_, sg)); f += [np.array([t for i in range(NR) for t in ((a[i], a[(i + 1) % NR], b[(i + 1) % NR]), (a[i], b[(i + 1) % NR], b[i]))]) for a, b in ((ids[0], ids[1]), (ids[1], ids[2]))]; f = np.vstack(f); u = np.unique(f); mp = np.full(len(v), -1); mp[u] = np.arange(len(u)); print('eye: faces', len(rf), '->', len(f), 'outer loop', len(l)); return v[u], mp[f]
def zip_(v, a, b, c, sg):
    """triangles between two rings that run the same way round"""
    A = lambda i: sg * np.arctan2(v[i][:, 2] - c[1], v[i][:, 0] - c[0]); ta = A(a); k = np.argmin(ta); a = np.roll(a, -k); ta = np.maximum.accumulate(np.unwrap(A(a))); tb = A(b); k = np.argmin(np.abs(np.angle(np.exp(1j * (tb - ta[0]))))); b = np.roll(b, -k); tb = np.maximum.accumulate(np.unwrap(A(b))); tb += 2 * math.pi * round((ta[0] - tb[0]) / (2 * math.pi)); i = j = 0; F = []; na, nb = len(a), len(b)
    while i < na or j < nb:
        ta1 = ta[i + 1] if i + 1 < na else ta[0] + 2 * math.pi; tb1 = tb[j + 1] if j + 1 < nb else tb[0] + 2 * math.pi
        if j >= nb or i < na and ta1 <= tb1: F.append((a[i % na], a[(i + 1) % na], b[j % nb])); i += 1
        else: F.append((a[i % na], b[(j + 1) % nb], b[j % nb])); j += 1
    return np.array(F)
