"""Triangle mesh operations of the Claude round: Loop subdivision with attributes, clipping by a scalar field, boundary loops, weighted reduction."""
from common import *
import scipy.sparse as sp
sys.path.extend(str(x) for x in (P.parent / 'claude_shared/meshlab_venv/lib').glob('python*/site-packages'))
def edges(f):
    e = np.sort(np.vstack([f[:, [1, 2]], f[:, [2, 0]], f[:, [0, 1]]]), 1); u, inv, n = np.unique(e, axis=0, return_inverse=True, return_counts=True); return u, inv.ravel(), n
def loop(f, n, smooth=True):
    """Returns the sparse matrix (new points from old) and the new faces."""
    u, inv, cnt = edges(f); m = len(f); mid = n + inv; a, b, c = f.T; ea, eb, ec = mid[:m], mid[m:2 * m], mid[2 * m:]; nf = np.vstack([np.c_[a, ec, eb], np.c_[b, ea, ec], np.c_[c, eb, ea], np.c_[ea, eb, ec]])
    bd = cnt == 1; opp = np.r_[a, b, c]; ne = len(u); k = np.arange(ne)
    if not smooth: E = sp.coo_matrix((np.full(2 * ne, .5), (np.r_[k, k], u.T.ravel())), (ne, n)); return sp.vstack([sp.identity(n), E]).tocsr(), nf
    w = np.where(bd, .5, .375); E = sp.coo_matrix((np.r_[w, w], (np.r_[k, k], u.T.ravel())), (ne, n)) + sp.coo_matrix((np.where(bd[inv], 0, .125), (inv, opp)), (ne, n))
    isb = np.zeros(n, bool); isb[u[bd].ravel()] = True; A = sp.coo_matrix((np.ones(2 * ne), (np.r_[u[:, 0], u[:, 1]], np.r_[u[:, 1], u[:, 0]])), (n, n)).tocsr(); dg = np.asarray(A.sum(1)).ravel(); be = np.where(dg > 3, 3 / (8 * np.maximum(dg, 1)), 3 / 16); I = sp.diags(np.where(isb, .75, 1 - dg * be)); ub = u[bd]; B = sp.coo_matrix((np.full(2 * len(ub), .125), (np.r_[ub[:, 0], ub[:, 1]], np.r_[ub[:, 1], ub[:, 0]])), (n, n)); O = sp.diags(np.where(isb, 0, be)) @ A; return sp.vstack([I + O + B, E]).tocsr(), nf
def clip(f, h, eps=.04):
    """Keeps h > 0. Returns matrix and faces; the cut follows the zero line exactly."""
    h = np.where(np.abs(h) < eps, 0, h); n = len(h); pos = h > 0; key = {}; I = []; out = []
    def cutp(i, j):
        k = (min(i, j), max(i, j))
        if k not in key: t = h[i] / (h[i] - h[j]); key[k] = n + len(I); I.append((i, j, t))
        return key[k]
    s = np.sign(h).astype(int)[f]; keep = (s >= 0).all(1) & (s > 0).any(1); out = [tuple(x) for x in f[keep]]
    for t in f[(s > 0).any(1) & (s < 0).any(1)]:
        poly = []
        for a in range(3):
            i, j = int(t[a]), int(t[(a + 1) % 3])
            if h[i] >= 0: poly.append(i)
            if h[i] * h[j] < 0: poly.append(cutp(i, j))
        out += [(poly[0], poly[k], poly[k + 1]) for k in range(1, len(poly) - 1)]
    out = np.array(out); r, c, d = [], [], []
    for k, (i, j, t) in enumerate(I): r += [n + k, n + k]; c += [i, j]; d += [1 - t, t]
    M = sp.coo_matrix((np.r_[np.ones(n), d], (np.r_[np.arange(n), r].astype(int), np.r_[np.arange(n), c].astype(int))), (n + len(I), n)).tocsr(); u, inv = np.unique(out, return_inverse=True); return M[u], inv.reshape(-1, 3)
def largest(f, n, least=0):
    lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(3 * len(f)), (f.ravel(), f[:, [1, 2, 0]].ravel())), (n, n)), directed=False)[1]; c = np.bincount(lab[f[:, 0]]); ok = (c > least) if least else c == c.max(); f = f[ok[lab[f[:, 0]]]]; u, inv = np.unique(f, return_inverse=True); return u, inv.reshape(-1, 3)
def loops(f):
    """Ordered boundary loops, with the surface on the left of each edge."""
    e = f[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2); S = set(map(tuple, e.tolist())); nx = {a: b for a, b in S if (b, a) not in S}; out = []
    while nx:
        a = next(iter(nx)); l = [a]; b = nx.pop(a)
        while b != a and b in nx: l.append(b); b = nx.pop(b)
        out.append(l)
    return out
def reduce(v, f, n, q=None, border=1., planar=.003, topo=True):
    import pymeshlab as ml; ms = ml.MeshSet(); ms.add_mesh(ml.Mesh(np.asarray(v, float), f.astype('i4'), v_scalar_array=np.ones(len(v)) if q is None else np.asarray(q, float)))
    ms.set_selection_all(allfaces=True, allverts=True)      # without a selection MeshLab freezes every border point, and a torn edge can never be reduced
    ms.meshing_decimation_quadric_edge_collapse(selected=True, targetfacenum=int(n), qualitythr=.35, preservenormal=True, preservetopology=topo, optimalplacement=True, planarquadric=True, planarweight=planar, preserveboundary=True, boundaryweight=border, qualityweight=q is not None); m = ms.current_mesh(); return m.vertex_matrix().copy(), m.face_matrix().astype(int).copy()
def taubin(v, f, it=3, lam=.5, mu=-.52):
    u, _, _ = edges(f); n = len(v); A = sp.coo_matrix((np.ones(2 * len(u)), (np.r_[u[:, 0], u[:, 1]], np.r_[u[:, 1], u[:, 0]])), (n, n)).tocsr(); d = np.maximum(np.asarray(A.sum(1)), 1)
    for _ in range(it):
        for k in (lam, mu): v = v + k * (A @ v / d - v)
    return v
_mo = None
def simplify(v, f, n, dens=None, nw=.6, sharp=None):
    """Quadric reduction by meshoptimizer: keeps a subset of the points (weights and leg coordinates carry over exactly) and walks along torn borders instead of freezing them.
    nw: weight of the smooth normal, so folds survive; dens: relative detail per point (scales position), done by locking nothing. Returns point indices and faces."""
    global _mo; import ctypes
    if _mo is None: _mo = ctypes.CDLL(str(N / 'meshopt.so')); _mo.meshopt_simplifyWithAttributes.restype = ctypes.c_size_t; _mo.meshopt_simplifyScale.restype = ctypes.c_float
    vp = np.ascontiguousarray(v, 'f4'); a = vnormals(v, f); a = np.c_[a, np.zeros(len(v)) if dens is None else dens]; a = np.ascontiguousarray(a, 'f4'); aw = np.array([nw, nw, nw, 0], 'f4'); ix = np.ascontiguousarray(f, 'u4').ravel(); out = np.zeros_like(ix); err = ctypes.c_float(0); pt = lambda x: x.ctypes.data_as(ctypes.c_void_p); z = ctypes.c_size_t; lock = None if sharp is None else np.ascontiguousarray(sharp, 'u1')
    k = _mo.meshopt_simplifyWithAttributes(pt(out), pt(ix), z(len(ix)), pt(vp), z(len(vp)), z(12), pt(a), z(16), pt(aw), z(4), None if lock is None else pt(lock), z(3 * int(n)), ctypes.c_float(1.), ctypes.c_uint(0), ctypes.byref(err)); u, inv = np.unique(out[:k], return_inverse=True); return u, inv.reshape(-1, 3).astype(int)
