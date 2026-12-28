"""Torn cloth and hide: ragged outlines as functions of metres along an edge, star-shaped holes, and a cut sheet turned into a shell with lining and rim."""
from limb import *
def fray(u, seed, small=.005, big=.016, bite=.6):
    """torn edge along u (metres): nibbles, a few deep skewed teeth and straight runs. + and - are bites and tongues"""
    g = np.random.default_rng(seed); x, y = [-.8], [0.]
    while x[-1] < 3:
        r = g.random(); s = 1 if g.random() < bite else -1
        if r < .42: w, d = g.uniform(.011, .019), small * g.uniform(.7, 1.4)
        elif r < .74: w, d = g.uniform(.020, .044), big * g.uniform(.5, 1.1)
        else: x.append(x[-1] + g.uniform(.018, .055)); y.append(g.uniform(-.5, .5) * small); continue
        x0 = x[-1]; x += [x0 + w * g.uniform(.2, .8), x0 + w]; y += [y[-1] + s * d, g.uniform(-.5, .5) * small]
    return np.interp(u, x, y)
def shag(u, seed, small=.004, big=.016, bite=.5):
    """edge of old hide along u (metres): long quiet runs that wander a little, few and unequal tears; the tufts on it are made in low.py"""
    g = np.random.default_rng(seed); x, y = [-.8], [0.]
    while x[-1] < 3:
        r = g.random(); s = 1 if g.random() < bite else -1
        if r < .80: x.append(x[-1] + g.uniform(.020, .070)); y.append(g.uniform(-1, 1) * small); continue
        w, d = g.uniform(.012, .050), big * g.uniform(.4, 1.3) ; x0 = x[-1]; x += [x0 + w * g.uniform(.25, .75), x0 + w]; y += [y[-1] + s * d, g.uniform(-1, 1) * small]
    return np.interp(u, x, y)
def star(phi, seed, n, r0, r1):
    g = np.random.default_rng(seed); a = np.sort((np.arange(2 * n) + g.uniform(-.3, .3, 2 * n)) / (2 * n) * 2 * math.pi); r = np.where(np.arange(2 * n) % 2, r0, r1) * g.uniform(.8, 1.2, 2 * n)
    return np.interp(np.mod(phi, 2 * math.pi), np.r_[a - 2 * math.pi, a, a + 2 * math.pi], np.r_[r, r, r])
def hole(v, n, c, seed, k, r0, r1, sq=1., rot=0.):
    """signed function of a torn hole round the point of the sheet nearest to c (negative inside)"""
    i = np.linalg.norm(v - c, axis=1).argmin(); c, no = v[i], n[i]; t = un(np.cross((0, 0, 1), no)); b = np.cross(no, t); q = v - c; u, w = q @ t, q @ b; u, w = u * math.cos(rot) + w * math.sin(rot), (-u * math.sin(rot) + w * math.cos(rot)) / sq
    return np.where((np.linalg.norm(q, axis=1) < .12) & (n @ no > 0), np.hypot(u, w) - star(np.arctan2(w, u), seed, k + 3, max(r0, .66 * r1), r1), 1.)
def biggest(v, f, *at):
    """keeps the largest connected piece"""
    f = tri(f); lab = np.arange(len(v))
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.vstack([f[:, :2], f[:, 1:]]); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), False); k = np.bincount(lab[f[:, 0]]).argmax(); v, f, *A = compact(v, f[lab[f[:, 0]] == k], *at); return (v, np.array(f, 'i4'), *A)
def shell(v, f, thick, *at):
    """outer sheet, lining `thick` metres (per vertex or one value) under it, and the rim between them; attributes of the lining are copies. Returns v, f, kind per triangle (0 outer, 1 lining, 2 rim), attributes"""
    f = tri(f); n = vnorm(v, f); N = len(v); V = np.vstack([v, v - n * (np.asarray(thick) * np.ones(N))[:, None]]); F = [f, f[:, ::-1] + N]; K = [np.zeros(len(f), int), np.ones(len(f), int)]
    for l in border(f): l = np.array(l); m = np.roll(l, -1); r = np.vstack([np.c_[m, l, l + N], np.c_[m, l + N, m + N]]); F.append(r); K.append(np.full(len(r), 2))
    return (V, np.vstack(F).astype('i4'), np.concatenate(K), *[np.concatenate([a, a]) for a in at])
def edge_distance(v, f, lim=.08):
    """metres along the sheet to its nearest border"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    e = edges(tri(f)); L = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) + 1e-6; b = np.concatenate([np.array(l) for l in border(tri(f))]); G = coo_matrix((np.r_[L, L], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v), len(v))).tocsr(); return np.minimum(dijkstra(G, indices=b, min_only=True, limit=lim), lim)
