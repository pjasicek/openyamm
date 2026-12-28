"""Step 4: her clothes as shells of the skin: vest and trousers drawn out of the body, taut over the hollows, cut along the lines of round 6 (front opening, armholes, hems: the
coverage is the accepted one), closed over the edge with a lining, wool rolls on the edges."""
import json
from scipy.interpolate import PchipInterpolator as PC
from skin import *
import geom as G
smin = lambda a, b, k: -np.log(np.exp(-a / k) + np.exp(-b / k)) * k
OPEN = PC(*np.array([(1.00, .0355), (1.168, .0355), (1.196, .0420), (1.243, .0435), (1.271, .0385), (1.30, .0325), (1.346, .030), (1.368, .0315), (1.396, .0355), (1.426, .042), (1.449, .049), (1.476, .061), (1.56, .10)]).T)
HEMZ, WAISTF = 1.086, PC([0, .048, .098, .130, .150, .30], [.953, .958, .984, 1.016, 1.032, 1.036])
def tight(X, F, N, base, n, keep, out=.006):
    """cloth: the skin moved out by `base`, pulled taut n times, never nearer than `out` to the skin; keep: where nothing is pulled"""
    A = smoother(len(X), F); Y = X + N * base[:, None]; Y0 = Y.copy()
    for _ in range(n): Y2 = A @ Y; Y = Y + (Y2 - Y) * (.6 * keep)[:, None]; g = ((Y - X) * N).sum(1); Y = Y + N * np.maximum(np.minimum(base, out) - g, 0)[:, None]
    return Y
class Envelope:
    """cloth radius round an axis: in every level slice the string pulled round the body, down every line of fall the taut line (share alpha)"""
    def __init__(s, X, T, axis, z0, z1, alpha, dz=.006, na=120, hull=True):
        from scipy.spatial import ConvexHull; from scipy.ndimage import gaussian_filter
        s.axis, s.z = axis, np.arange(z0, z1 + dz / 2, dz); s.a = np.linspace(-np.pi, np.pi, na, endpoint=False); D = np.c_[np.sin(s.a), -np.cos(s.a), 0 * s.a]; R = np.zeros((len(s.z), na))
        for i, z in enumerate(s.z):
            c = np.array([*axis(z), z]); t = fast.cast(np.repeat(c[None], na, 0) + D * .45, -D, X, T, far=False); r = np.where(np.isfinite(t) & (t < .45), .45 - t, np.nan); r = np.interp(np.arange(na), np.nonzero(np.isfinite(r))[0], r[np.isfinite(r)], period=na)
            if hull:
                p = D[:, :2] * r[:, None]; h = ConvexHull(p).equations; q = D[:, :2] @ h[:, :2].T; r = np.where(q > 1e-9, -h[:, 2] / np.maximum(q, 1e-9), 9.).min(1)
            R[i] = r
        E = R.copy()
        for k in range(na):                                 # upper hull over the height
            st = []
            for i in range(len(s.z)):
                while len(st) > 1 and (R[st[-1], k] - R[st[-2], k]) * (i - st[-2]) <= (R[i, k] - R[st[-2], k]) * (st[-1] - st[-2]): st.pop()
                st.append(i)
            E[:, k] = np.interp(np.arange(len(s.z)), st, R[st, k])
        al = alpha(s.a[None], s.z[:, None]) if callable(alpha) else alpha; s.R = gaussian_filter(R + (E - R) * al, (1.6, 2.0), mode=('nearest', 'wrap'))
    def at(s, P_):
        c = np.array([s.axis(z) for z in P_[:, 2]]); d = P_[:, :2] - c; a = np.arctan2(d[:, 0], -d[:, 1]); fa = (a + np.pi) / (2 * np.pi) * len(s.a); i = np.floor(fa).astype(int); u = fa - i; fz = np.clip((P_[:, 2] - s.z[0]) / (s.z[1] - s.z[0]), 0, len(s.z) - 1.001); j = fz.astype(int); w = fz - j; n = len(s.a); g = lambda j_: s.R[j_, i % n] * (1 - u) + s.R[j_, (i + 1) % n] * u; return c, d, np.linalg.norm(d, axis=1), g(j) * (1 - w) + g(j + 1) * w
    def out(s, Y, base, share):
        """moves Y outwards to the envelope + base, never inwards"""
        c, d, r, R = s.at(Y); k = np.maximum(R + base - r, 0) * share; o = Y.copy(); o[:, :2] += d / np.maximum(r, 1e-6)[:, None] * k[:, None]; return o
def membrane(X, F, free):
    """the free points hang evenly between the fixed ones: a chest without breasts, whose points lie in order for the cloth"""
    from scipy.sparse.linalg import spsolve
    A = sp.eye(len(X)) - smoother(len(X), F); A = A.tocsr(); i, j = np.nonzero(free)[0], np.nonzero(~free)[0]; Y = X.copy(); Y[i] = spsolve(A[i][:, i].tocsc(), -(A[i][:, j] @ X[j])); return Y
def relax(Y, X, F, N, n, keep, out):
    A = smoother(len(X), F)
    for _ in range(n): Y = Y + (A @ Y - Y) * (.5 * keep)[:, None]; g = ((Y - X) * N).sum(1); Y = Y + N * (np.maximum(out - g, 0) * (keep > .02))[:, None]
    return Y
def settle(Y, X, F, N, pushes, w, n=40, out=.0045):
    """the cloth slides on its own form until its points lie evenly: relaxed, then set back outside the envelopes and the skin"""
    A = smoother(len(X), F)
    for _ in range(n):
        Y = Y + (A @ Y - Y) * (.55 * w)[:, None]
        for e, base, sh, sg in pushes: Y = e.out(Y * sg, base, sh) * sg
    return Y
def fields_vest(K, Y, parts=False):
    x, y, z = np.abs(Y[:, 0]), Y[:, 1], Y[:, 2]; f = ss(.030, -.020, y)
    ring = (np.hypot(x / .0655, np.minimum(y - .012, 0) / .0515) - 1) * .058; zc = 1.452 + .34 * np.clip(.060 - y, 0, .08); neck = -smin(-ring, -(zc - z), .006)                     # the collar line runs level round the nape
    front = x - OPEN(np.clip(z, 1.0, 1.56)); front = front * 1. + (1 - f) * .10; o = smin(neck, front, .006)
    oval = (np.hypot((y + .020 + .10 * (1.378 - z) * .35) / np.where(y < -.02, .083, .080), (z - 1.386) / np.where(z < 1.386, .108, .125)) - 1) * .085; arm = -smin(x - .1125, -np.minimum(oval, .05 - K.of('upperarm', 'lowerarm') * .25), .005); 
    if parts: return arm, neck
    return smin(o, arm, .004), z - HEMZ
def fields_legs(K, Y, rng=None):
    x, y, z = np.abs(Y[:, 0]), Y[:, 1], Y[:, 2]; w = np.where(y < 0, WAISTF(np.clip(x, 0, .29)), 1.036); w = w + (1.036 - w) * ss(-.050, .0, y) * (y < 0); up = w - z
    a = np.arctan2(Y[:, 1] - .018, x - .180); s = Y[:, 0] > 0; tear = .0065 * np.sin(5 * a + 1.1 * s) + .005 * np.sin(11 * a + 2 * s) + .003 * np.sin(17 * a + 1); up = up - .012 * ss(.03, .08, Y[:, 1]) * ss(.06, .0, x); return up, z - (.246 + tear)
# folds: crotch (running up and outwards from the crotch), below and beside the knee, above the hem where the cloth stands on itself; mm high, mm wide
# sprite (sa0, sa2, sa3, sa4): smooth cloth over seat and thigh, a soft crease in the crotch and under the seat, a few uneven ones at the knee; no rings (review of STOP B)
FOLDS = [('f', [(.020, .868), (.058, .888), (.098, .896)], 1.5, 12), ('f', [(.030, .842), (.066, .856)], -1.2, 12),
         ('f', [(.128, .548), (.150, .532), (.172, .536)], 2.6, 12), ('f', [(.150, .506), (.176, .494), (.196, .500)], -2.0, 12), ('f', [(.124, .476), (.146, .462), (.170, .470)], 2.2, 13), ('f', [(.176, .322), (.198, .306), (.216, .312)], 1.8, 13),
         ('b', [(.036, .826), (.078, .812), (.118, .822)], 1.8, 13),
         ('b', [(.108, .528), (.136, .514), (.166, .522)], 2.8, 12), ('b', [(.132, .494), (.158, .482), (.186, .492)], -2.4, 12), ('b', [(.112, .462), (.134, .452), (.156, .458)], 2.0, 13), ('b', [(.150, .316), (.176, .300), (.200, .306)], 1.8, 13)]
VFOLDS = [('f', [(.062, 1.218), (.090, 1.196), (.122, 1.190)], 1.9, 6), ('f', [(.056, 1.196), (.086, 1.172), (.120, 1.166)], -1.6, 6), ('f', [(.060, 1.150), (.092, 1.136), (.124, 1.140)], 1.5, 6), ('f', [(.092, 1.300), (.104, 1.330), (.108, 1.365)], 1.5, 6), ('b', [(.040, 1.150), (.082, 1.132), (.120, 1.136)], 1.8, 7), ('b', [(.036, 1.176), (.080, 1.166), (.118, 1.170)], -1.4, 7), ('b', [(.074, 1.30), (.090, 1.36), (.096, 1.42)], 1.4, 8)]
def shells(K, fine=False):
    """dict of cut cloths (geom.Mesh, columns: normal 3 + weights 68) and the bare skin"""
    X, F = K.B, K.F; N = normals(X, F); T = tris(F); z = X[:, 2]; arm = K.of('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); hd = K.of('neck', 'head'); o = {}
    # --- vest: one thickness of cloth, taut between the breasts, to the hem and down the back
    base = np.full(len(X), .0060) + .0015 * ss(1.25, 1.12, z) + .003 * ss(-.03, -.11, X[:, 1]) * ss(1.10, 1.18, z); keep = ss(.6, .2, arm) * ss(1.50, 1.44, z); trunk = T[(arm[T] < .25).all(1)]; e = Envelope(X, trunk, lambda z: (0., .0), 1.06, 1.42, lambda a, z: (.12 + .50 * ss(1.10, 1.23, z)) * (1 - .55 * ss(1.0, 2.2, np.abs(a)))); sh = ss(1.40, 1.33, z) * ss(1.03, 1.07, z) * ss(.5, .2, arm); Y = X + N * base[:, None]; B0 = membrane(X, F, (z > 1.165) & (z < 1.395) & (X[:, 1] < -.045) & (arm < .05)); c, d, r, R = e.at(B0); Q = B0.copy(); Q[:, :2] = c + d / np.maximum(r, 1e-6)[:, None] * (R + base)[:, None]; Y = Y + (Q - Y) * sh[:, None]; Y = relax(Y, X, F, N, 12, keep * ss(1.33, 1.39, z), .005); ea, en = fields_vest(K, Y, True); lie = np.maximum(ss(.030, .004, np.abs(ea)) * (z > 1.27), ss(.026, .006, np.abs(en)) * (X[:, 1] > -.01) * (z > 1.38)); Y = Y + (X + N * .0022 - Y) * lie[:, None]; NY = normals(Y, F); L = lay_(Y, T, VFOLDS); Y = shape(Y, NY, L); NY = normals(Y, F); a, h = fields_vest(K, Y); k = (z[T] > 1.0).all(1) & (z[T] < 1.56).all(1) & (arm[T] < .97).all(1); m = G.Mesh(Y, np.c_[NY, K.W, a, h], T[k]); m = m.clip(m.A[:, -2]); m = m.clip(m.A[:, -1]); m.A = m.A[:, :-2]; o['vest'] = big(m)
    # --- trousers
    base = .0045 + .0035 * ss(.95, .80, z) + .0065 * ss(.42, .26, z); base = np.asarray(base); keep = np.where(z > .60, .55, 1.); XM = membrane(X, F, ((np.abs(X[:, 0]) < .062) & (X[:, 1] > .0) & (z > .825) & (z < .985)) | ((np.abs(X[:, 0]) < .055) & (X[:, 1] <= .0) & (z > .825) & (z < .93))); Y = XM + normals(XM, F) * base[:, None]; seat = Envelope(X, T[(arm[T] < .3).all(1)], lambda z: (0., .0), .815, 1.05, .18); s1 = ss(.845, .905, z) * ss(1.06, 1.03, z) * (arm < .3); Y = seat.out(Y, base, s1); left = T[(X[T][:, :, 0] > .0).all(1) & (arm[T] < .3).all(1)]; ax = lambda z: (np.interp(z, [.08, .499, .82], [.194, .148, .098]), np.interp(z, [.08, .30, .499, .82], [.018, .020, -.010, -.008])); leg = Envelope(X, left, ax, .225, .80, .72); sg = np.where(X[:, 0] < 0, -1, 1.)[:, None] * [1, 0, 0] + [0, 1, 1]; s2 = ss(.82, .74, z) * ss(.20, .235, z); Y = leg.out(Y * sg, base, s2) * sg; inner = ss(.075, .050, np.abs(X[:, 0])) * ss(.80, .83, z); Y = relax(Y, X, F, N, 10, ss(1.05, 1.0, z) * (1 - inner), .004); Y = relax(Y, X, F, N, 8, .021 * 0 + inner * .9, -9.); NY = normals(Y, F); L = lay_(Y, T, FOLDS); Y = shape(Y, NY, L); NY = normals(Y, F); a, h = fields_legs(K, Y); k = (z[T] > .18).all(1) & (z[T] < 1.10).all(1) & (arm[T] < .3).all(1); m = G.Mesh(Y, np.c_[NY, K.W, a, h], T[k]); m = m.clip(m.A[:, -2]); m = m.clip(m.A[:, -1]); m.A = m.A[:, :-2]; o['trousers'] = big(m); return o
def lay_(V, f, S_):
    import skin; s = skin.S; skin.S = S_; r = lay(V, f, 0); skin.S = s; return r
def big(m):
    """the largest piece only"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; F = m.F; g = coo_matrix((np.ones(F.size), (F.ravel(), F[:, [1, 2, 0]].ravel())), shape=(len(m.X),) * 2); _, c = connected_components(g, directed=False); q = np.bincount(c[F[:, 0]]).argmax(); return G.Mesh(m.X, m.A, F[c[F[:, 0]] == q]).compact()
if __name__ == '__main__':
    K = Skin(1); o = shells(K); vs, fs, cs, n = [K.X], [tris(K.F)], [np.tile([.47, .43, .40], (2 * len(K.F), 1))], len(K.X)
    for k, c in (('vest', (.30, .36, .30)), ('trousers', (.28, .33, .30))):
        m = o[k]; print(k, len(m.F), [len(l) for l in G.loops(m.F)]); vs.append(m.X); fs.append(m.F + n); cs.append(np.tile(c, (len(m.F), 1))); n += len(m.X)
    v, f, c = np.vstack(vs), np.vstack(fs), np.vstack(cs); fast.save([[fast.draw(v, f, c, a, 0, (0, 0, 1.28), .55, 700, 2) for a in (0, -45, -90, 180)], [fast.draw(v, f, c, a, 0, (0, 0, .60), .95, 700, 2) for a in (0, -45, -90, 180)]], P / 'work/tmp/dress.png')
