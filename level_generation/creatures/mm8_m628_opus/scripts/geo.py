"""Shared geometry: lofts measured on a sculpted field, rings, caps, sheets with holes, thinning, saving. All meshes are (vertices, triangles).
A part file work/s_<name>.npz holds, per part, <part>|hv |hf (detailed) and |lv |lf (game mesh)."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-15)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def tri(q): q = np.asarray(q); return q if q.shape[1] == 3 else np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def clean(v, f):
    f = np.asarray(f); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; u, i = np.unique(f, return_inverse=True); return np.asarray(v)[u], i.reshape(-1, 3)
def join(*ms): o = np.cumsum([0] + [len(v) for v, f in ms]); return np.concatenate([v for v, f in ms]), np.concatenate([np.asarray(f) + a for (v, f), a in zip(ms, o)])
def flip(m): return m[0], m[1][:, ::-1]
def volume(v, f): q = v[f] - v.mean(0); return np.einsum('ij,ij->', q[:, 0], np.cross(q[:, 1], q[:, 2]))
def outward(m): return m if volume(*m) > 0 else flip(m)
def normals(v, f):
    n = np.zeros_like(v); g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for i in range(3): np.add.at(n, f[:, i], g)
    return unit(n)
def mirror(m): return m[0] * [-1, 1, 1], m[1][:, ::-1]
class Parts:
    def __init__(s, name): s.name, s.d, s.n = name, {}, []
    def add(s, part, hi, lo):
        hi = (np.asarray(hi[0], 'f4'), tri(hi[1]).astype('i4')); lo = (np.asarray(lo[0], float), np.asarray(lo[1]).astype('i4')); s.n.append(part)
        s.d.update({part + '|hv': hi[0], part + '|hf': hi[1], part + '|lv': lo[0], part + '|lf': lo[1]}); print(f'{part:20s} detailed {len(hi[1]):7d}  game {len(lo[1]):5d}', flush=True)
    def save(s): np.savez_compressed(P / f'work/s_{s.name}.npz', names=np.array(s.n), **s.d)
def ring_faces(k, m, close=False):
    """k rings of m points each -> triangles; quads are split along the same diagonal."""
    return np.array([q for i in range(k if close else k - 1) for j in range(m) for a, b, c, d in [(i * m + j, i * m + (j + 1) % m, ((i + 1) % k) * m + (j + 1) % m, ((i + 1) % k) * m + j)] for q in ((a, b, c), (a, c, d))])
def along(C, T):
    """Points of the polyline/spline C at arc shares T."""
    from sdf import spline
    q = spline(np.asarray(C, float), 200); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; s /= s[-1]; return np.array([np.interp(T, s, q[:, i]) for i in range(q.shape[1])]).T
def loft(F, C, T, m, front=(0, -1, 0), caps=(True, True), fat=True, rmax=.12, turn=.5, r0=.0015, tip=(0, 0)):
    """Game mesh of a long form: rings of m points around the centre line C at arc shares T, each point on the surface of the field F.
    fat: the polygon keeps the area of the round section. caps: closed by a fan; tip: how far the cap's middle stands out."""
    c = along(C, np.asarray(T, float)); t = unit(np.gradient(along(C, np.linspace(0, 1, 101)), axis=0)); t = np.array([np.interp(T, np.linspace(0, 1, 101), t[:, i]) for i in range(3)]).T; t = unit(t); r = np.arange(0, rmax, .0006); V = []; g = math.sqrt(2 * math.pi / (m * math.sin(2 * math.pi / m))) if fat else 1
    for a, d in zip(c, t):
        x = unit(np.asarray(front, float) - d * (d @ np.asarray(front, float))); y = np.cross(d, x)
        for b in np.arange(m) + turn:
            rs = []
            for e in (-.25, 0, .25):
                an = 2 * math.pi * (b + e) / m; u = x * math.cos(an) + y * math.sin(an); q = ((a + np.outer(r, u)) - F.lo) / F.h; w = map_coordinates(F.d, q.T, order=1, mode='nearest'); o = np.nonzero(w > 0)[0]; rs.append(r[o[0]] if len(o) else r[-1])
            an = 2 * math.pi * b / m; V.append(a + (x * math.cos(an) + y * math.sin(an)) * max(r0, np.median(rs) * g))
    k = len(c); V = np.array(V); f = ring_faces(k, m).tolist()
    for e, (q, i, s) in enumerate(((caps[0], 0, -1), (caps[1], k - 1, 1))):
        if q and tip[e]: V = np.vstack([V, V[i * m:i * m + m].mean(0) + t[i] * s * tip[e]]); n = len(V) - 1; f += [(i * m + (j + 1) % m, i * m + j, n) if i == 0 else (i * m + j, i * m + (j + 1) % m, n) for j in range(m)]
        elif q: f += [(i * m, i * m + j + 1, i * m + j) if i == 0 else (i * m, i * m + j, i * m + j + 1) for j in range(1, m - 1)]
    m_ = V, np.array(f); return outward(m_)
def band(C, r, m, k, close=True, up=None, turn=0., flat=1.):
    """Round bar along a curve: k rings of m points; r one radius or one per curve point; flat < 1 squeezes it across `up`."""
    C = np.asarray(C, float); r = np.broadcast_to(np.asarray(r, float), len(C)); D = np.c_[C, r]; D = np.vstack([D, D[:1]]) if close else D; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D[:, :3], axis=0), axis=1))]; q = np.linspace(0, s[-1], k + 1)[:-1] if close else np.linspace(0, s[-1], k); c = np.array([np.interp(q, s, D[:, i]) for i in range(4)]).T; p, r = c[:, :3], c[:, 3]
    t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)) if close else unit(np.gradient(p, axis=0)); o = unit((p - p.mean(0)) if up is None else np.broadcast_to(np.asarray(up, float), p.shape)); o = unit(o - t * (o * t).sum(1)[:, None]); b = np.cross(t, o); g = math.sqrt(2 * math.pi / (m * math.sin(2 * math.pi / m))); V = np.array([p[i] + (o[i] * math.cos(a) * flat + b[i] * math.sin(a)) * r[i] * g for i in range(len(p)) for a in 2 * math.pi * (np.arange(m) + turn) / m]); f = ring_faces(len(p), m, close).tolist()
    if not close: f += [(0, j + 1, j) for j in range(1, m - 1)] + [((k - 1) * m, (k - 1) * m + j, (k - 1) * m + j + 1) for j in range(1, m - 1)]
    f = np.array(f); n = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); c_ = p[np.minimum(f[:, 0] // m, len(p) - 1)]; return V, (f if (n * (V[f].mean(1) - c_)).sum() > 0 else f[:, ::-1])
def rings(R, close=False, caps=(False, False)):
    """Rings (k, m, 3) given point by point."""
    R = np.asarray(R, float); k, m = R.shape[:2]; f = ring_faces(k, m).tolist()
    if caps[0]: f += [(0, j + 1, j) for j in range(1, m - 1)]
    if caps[1]: f += [((k - 1) * m, (k - 1) * m + j, (k - 1) * m + j + 1) for j in range(1, m - 1)]
    return R.reshape(-1, 3), np.array(f)
def inside(poly, q):
    """2D points q inside the closed polygon."""
    p = np.asarray(poly, float); a, b = p, np.roll(p, -1, 0); x, y = q[:, 0:1], q[:, 1:2]; c = ((a[:, 1] <= y) & (b[:, 1] > y)) | ((b[:, 1] <= y) & (a[:, 1] > y)); d = np.where(b[:, 1] - a[:, 1] == 0, 1e-12, b[:, 1] - a[:, 1]); return (c & (x < a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / d)).sum(1) % 2 == 1
def thin(v, f, n, qual=None, border=1.0, planar=True, topo=True, keep=None):
    import pymeshlab as ml
    if len(f) <= n: return v, f
    kw = {} if qual is None else {'v_scalar_array': np.asarray(qual, float)}; ms = ml.MeshSet(verbose=False); ms.add_mesh(ml.Mesh(np.asarray(v, float), np.asarray(f, np.int32), **kw))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n), qualitythr=.4, preserveboundary=border <= 1 if keep is None else keep, boundaryweight=border, preservenormal=True, preservetopology=topo, optimalplacement=True, planarquadric=planar, planarweight=.0008, qualityweight=qual is not None, autoclean=True); m = ms.current_mesh(); return clean(m.vertex_matrix().copy(), m.face_matrix().copy())
def grow(P_, v, f):
    """Pushes a thinned mesh back out so that it keeps the volume of the detailed one (thin bones lose width otherwise)."""
    v = v.copy(); a, b = volume(*P_), volume(v, f)
    if a > 0 and b > 0: c = v.mean(0); n = normals(v, f); A = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() / 2; v += n * float(np.clip((a - b) / 6 / max(A, 1e-9), 0, .003))
    return v, f
def clip(v, f, g):
    """Keeps the part of the mesh where the vertex value g > 0; crossed triangles are cut exactly, so holes get clean edges."""
    v = list(map(tuple, np.asarray(v, float))); g = np.asarray(g, float); out = []; new = {}
    s = g[f] > 0; n = s.sum(1); out += f[n == 3].tolist()
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in new: t = np.clip(g[k[0]] / (g[k[0]] - g[k[1]]), .02, .98); new[k] = len(v); v.append(tuple(np.array(v[k[0]]) * (1 - t) + np.array(v[k[1]]) * t))
        return new[k]
    for q, m in zip(f[(n == 1) | (n == 2)], s[(n == 1) | (n == 2)]):
        if m.sum() == 1: i = int(np.argmax(m)); a, b, c = q[i], q[(i + 1) % 3], q[(i + 2) % 3]; out.append([a, mid(a, b), mid(a, c)])
        else: i = int(np.argmin(m)); a, b, c = q[i], q[(i + 1) % 3], q[(i + 2) % 3]; x, y = mid(a, b), mid(a, c); out += [[x, b, c], [x, c, y]]
    return clean(np.array(v), np.array(out))
def pieces(v, f):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    r = f[:, [0, 1, 2]].ravel(); c = f[:, [1, 2, 0]].ravel(); return connected_components(coo_matrix((np.ones(len(r)), (r, c)), (len(v),) * 2), directed=False)[1]
def biggest(v, f): l = pieces(v, f); k = np.bincount(l[f[:, 0]]).argmax(); return clean(v, f[l[f[:, 0]] == k])
def edges1(f):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); k = np.sort(e, 1); u, i, n = np.unique(k, axis=0, return_inverse=True, return_counts=True); return e[n[i.ravel()] == 1]
def loops(f):
    """Closed borders of a sheet as vertex lists, longest first."""
    nx = {}; [nx.setdefault(a, []).append(b) for a, b in edges1(f)]; L = []
    while nx:
        a = next(iter(nx)); q = [a]
        while True:
            b = nx[q[-1]].pop()
            if not nx[q[-1]]: del nx[q[-1]]
            if b == a or b not in nx: break
            q.append(b)
        L.append(q)
    return sorted(L, key=lambda q: -len(q))
def smooth_loop(p, n, k):
    """Closed curve resampled to n points, smoothed k times."""
    p = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, s[-1], n + 1)[:-1]; p = np.array([np.interp(q, s, p[:, i]) for i in range(3)]).T
    for _ in range(k): p = .5 * p + .25 * (np.roll(p, 1, 0) + np.roll(p, -1, 0))
    return p
def thick(v, f, t, nor=None):
    """A sheet as plate: outer face, inner face t further in, closed along every border. Returns the plate and a mask of the inner faces."""
    n = normals(v, f) if nor is None else nor; e = edges1(f); k = len(v); st = np.concatenate([np.c_[e[:, 1], e[:, 0], e[:, 0] + k], np.c_[e[:, 1], e[:, 0] + k, e[:, 1] + k]]); return (np.vstack([v, v - n * np.reshape(t, (-1, 1))]), np.concatenate([f, f[:, ::-1] + k, st])), np.r_[np.zeros(len(f), int), np.ones(len(f), int), np.full(len(st), 2)]
def poly2(pts, u, v):
    """Signed distance to a closed polygon in a plane (negative inside), for arrays."""
    p = np.asarray(pts, float); u, v = np.asarray(u, float), np.asarray(v, float); d = np.full(u.shape, 1e9); s = np.zeros(u.shape, bool)
    for a, b in zip(p, np.roll(p, -1, 0)):
        e = b - a; t = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - e[0] * t, v - a[1] - e[1] * t)); s ^= ((a[1] <= v) != (b[1] <= v)) & (u < a[0] + (v - a[1]) * e[0] / (e[1] if abs(e[1]) > 1e-12 else 1e-12))
    return np.where(s, -d, d)
def closed(pts, n=60):
    """Smooth closed curve through 2D points."""
    from sdf import spline
    p = np.asarray(pts, float); k = len(p); q = np.vstack([p, p, p, p[:1]]); s_ = spline(np.c_[q, np.zeros(len(q))], 40 * 3 * k)[:, :2]; a = len(s_) // 3; s_ = s_[a:2 * a]; return s_[np.linspace(0, len(s_), n, endpoint=False).astype(int)]

def half_thin(v, f, n, qual=None, border=6., eps=.0004):
    """Symmetric game mesh: the +X half of a detailed mesh thinned to n triangles, its middle line kept on x = 0, mirrored and welded."""
    v, f = clip(v, f, v[:, 0] - 1e-6); v[np.abs(v[:, 0]) < 2e-5, 0] = 0; lv, lf = thin(v, f, n, None if qual is None else qual(v), border=border); e = np.unique(edges1(lf)); m = e[np.abs(lv[e, 0]) < .0035]; lv[m, 0] = 0
    lf = lf[~(lv[lf][:, :, 0] == 0).all(1)]; k = len(lv); idx = np.arange(k) + k; idx[m] = m; w = np.vstack([lv, lv * [-1, 1, 1]]); return clean(w, np.concatenate([lf, idx[lf][:, ::-1]]))
def slivers(v, f, deg=8.):
    a = v[f]; q = [unit(a[:, (i + 1) % 3] - a[:, i]) for i in range(3)]; an = np.degrees(np.arccos(np.clip(np.stack([-(q[i] * q[(i + 2) % 3]).sum(1) for i in range(3)], 1), -1, 1))); return an.min(1) < deg

def rounded(F, C, T, m, front=(0, -1, 0), ends=((), ()), rmax=.12, turn=.5):
    """loft with ends shaped by hand: ends = rings (metres beyond the last measured ring, scale), last one closed by a fan."""
    v, f = loft(F, C, T, m, front, (False, False), True, rmax, turn); k = len(T); Q = v[:k * m].reshape(k, m, 3); c = along(C, np.asarray(T, float)); fine = along(C, np.linspace(0, 1, 201)); a, b = -unit(fine[2] - fine[0]), unit(fine[-1] - fine[-3]); R = list(Q)
    for d, s in ends[1]: R.append(Q[-1].mean(0) + (Q[-1] - Q[-1].mean(0)) * s + b * d)
    for d, s in ends[0]: R.insert(0, Q[0].mean(0) + (Q[0] - Q[0].mean(0)) * s + a * d)
    return outward(rings(R, caps=(True, True)))
