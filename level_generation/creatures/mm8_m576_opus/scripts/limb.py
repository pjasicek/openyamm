"""Limbs as tubes: the arm or leg axis, its surface as a radius map r(t, angle), folds laid on such maps by hand, and the trunk as a polar map. Used by garments.py and boots.py."""
from geo import *
from scipy.ndimage import map_coordinates as mc_, gaussian_filter
def map_coordinates(g, c, order=1):
    x, y = np.broadcast_arrays(*c); return mc_(g, [np.atleast_1d(x), np.atleast_1d(y)], order=order).reshape(x.shape)
def Rz(v, c, s): return np.stack([v[..., 0] * c - v[..., 1] * s, v[..., 0] * s + v[..., 1] * c, v[..., 2]], -1)
class Limb:
    """axis: control points; front: direction of angle 0 (then angle grows toward cross(tangent, front)). r[t, a] in metres, filled by ray casts from the axis."""
    def __init__(s, pts, front, tree, n=160, S=96, rmax=.12, blur=(1.5, 1.5)):
        s.c = spline(pts, n); s.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.c, axis=0), axis=1))]; s.len = s.L[-1]; t = un(np.gradient(s.c, axis=0)); f = np.asarray(front, float); s.t = t
        s.f = un(f - t * (t @ f)[:, None]); s.b = np.cross(t, s.f); s.n, s.S = n, S; a = np.linspace(0, 2 * math.pi, S, endpoint=False); d = np.cos(a)[None, :, None] * s.f[:, None] + np.sin(a)[None, :, None] * s.b[:, None]; o = np.repeat(s.c[:, None], S, 1)
        r = tree.ray(o.reshape(-1, 3), d.reshape(-1, 3), 1.)[0].reshape(n, S); r = np.where(np.isfinite(r), r, rmax); s.r = gaussian_filter(np.minimum(r, rmax), blur, mode=('nearest', 'wrap'))
    def at(s, x): return np.stack([np.interp(x, s.L, s.c[:, k]) for k in range(3)], -1)
    def frame(s, x): return [un(np.stack([np.interp(x, s.L, m[:, k]) for k in range(3)], -1)) for m in (s.t, s.f, s.b)]
    def point(s, x, a, r):
        """x metres along, a angle, r radius (broadcast)"""
        x, a, r = np.broadcast_arrays(x, a, r); _, f, b = s.frame(x); return s.at(x) + r[..., None] * (np.cos(a)[..., None] * f + np.sin(a)[..., None] * b)
    def R(s, x, a): return map_coordinates(np.pad(s.r, ((0, 0), (0, 1)), mode='wrap'), [np.clip(np.interp(x, s.L, np.arange(s.n)), 0, s.n - 1), (a % (2 * math.pi)) / (2 * math.pi) * s.S], order=1)
    def local(s, p):
        """x along, angle, radius of points near the limb"""
        p = np.asarray(p); sh = p.shape[:-1]; q = p.reshape(-1, 3); from scipy.spatial import cKDTree
        i = cKDTree(s.c).query(q)[1]; x = s.L[i] + ((q - s.c[i]) * s.t[i]).sum(1); _, f, b = s.frame(x); d = q - s.at(x); return x.reshape(sh), np.arctan2((d * b).sum(1), (d * f).sum(1)).reshape(sh), np.hypot((d * b).sum(1), (d * f).sum(1)).reshape(sh)
def smoothstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def folds(x, a, r, F):
    """Height (m) of hand-laid cloth folds on a tube. F: rows (x0, deg0, x1, deg1, bow, width mm, height mm[, sharp]): a ridge from one end to the other, bowed along the tube by bow metres, tapering at both ends, with a valley on the side the bow points to."""
    h = np.zeros(np.broadcast(x, a).shape); r = float(np.mean(r)); t = np.linspace(0, 1, 48)
    for q in F:
        x0, d0, x1, d1, bow, w, H = q[:7]; w *= 1e-3; ca = np.radians(d0 + (d1 - d0) * t); cx = x0 + (x1 - x0) * t + bow * 4 * t * (1 - t); da = (a[..., None] - ca + math.pi) % (2 * math.pi) - math.pi; dx = x[..., None] - cx; D = np.hypot(da * r, dx); i = D.argmin(-1); m = np.take_along_axis(D, i[..., None], -1)[..., 0]
        ti = t[i]; tx, ta = np.gradient(cx, t), np.gradient(ca, t) * r; sg = np.sign(np.take_along_axis(da, i[..., None], -1)[..., 0] * r * tx[i] - np.take_along_axis(dx, i[..., None], -1)[..., 0] * ta[i]) * (np.sign(bow) or 1); sd = m * sg; env = np.sin(math.pi * np.clip(ti * .94 + .03, 0, 1)) ** .7; wl = w * (.55 + .45 * env)
        h = h + H * 1e-3 * env * (np.exp(-(sd / wl) ** 2) - .6 * np.exp(-((sd + 1.7 * wl) / (1.05 * wl)) ** 2)) * (np.abs(m) < 5 * w)
    return h
class Trunk:
    """The trunk as r(a, z) round a vertical axis; a = 0 in front, growing to her left (+x)."""
    def __init__(s, tree, z0=.86, z1=1.36, n=200, S=240, blur=(2, 2), rmax=.19):
        s.z = np.linspace(z0, z1, n); s.S = S; a = np.linspace(0, 2 * math.pi, S, endpoint=False); s.yc = np.full(n, -.02); r = None
        for _ in range(2):
            Z, A = np.meshgrid(s.z, a, indexing='ij'); o = np.stack([0 * A, np.repeat(s.yc[:, None], S, 1), Z], -1); d = np.stack([np.sin(A), -np.cos(A), 0 * A], -1); r = tree.ray(o.reshape(-1, 3), d.reshape(-1, 3), 1.)[0].reshape(n, S); r = np.where(np.isfinite(r), r, rmax); r = np.minimum(r, rmax); s.yc = gaussian_filter(s.yc + (r[:, S // 2] - r[:, 0]) / 2, 12)
        s.r = gaussian_filter(r, blur, mode=('nearest', 'wrap'))
    def R(s, a, z): return map_coordinates(np.pad(s.r, ((0, 0), (0, 1)), mode='wrap'), [np.clip(np.interp(z, s.z, np.arange(len(s.z))), 0, len(s.z) - 1), (np.asarray(a) % (2 * math.pi)) / (2 * math.pi) * s.S], order=1)
    def pt(s, a, z, off=0.): a, z, off = np.broadcast_arrays(np.asarray(a, float), z, off); r = s.R(a, z) + off; return np.stack([np.sin(a) * r, np.interp(z, s.z, s.yc) - np.cos(a) * r, z], -1)
    def local(s, p): y = p[..., 1] - np.interp(p[..., 2], s.z, s.yc); return np.arctan2(p[..., 0], -y), np.hypot(p[..., 0], y)
def poly_dist(px, py, L):
    """signed distance of points to an open polyline L (n,2): positive on the left of its direction"""
    L = np.asarray(L, float); best = np.full(np.shape(px), 9.); sg = np.ones(np.shape(px))
    for (x0, y0), (x1, y1) in zip(L[:-1], L[1:]):
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy), 0, 1); d = np.hypot(px - x0 - t * dx, py - y0 - t * dy); c = dx * (py - y0) - dy * (px - x0); k = d < best - 1e-9; best = np.where(k, d, best); sg = np.where(k, np.sign(c), sg)
    return best * sg
def clip(v, f, d, *at):
    """keeps the part of a triangle mesh with d > 0, cutting triangles exactly on d = 0; at: vertex attributes"""
    f = tri(f); d = np.where(np.abs(d) < 1e-7, 1e-7, d); s = d[f] > 0; full = f[s.all(1)]; V, A = [v], [np.asarray(a, float).reshape(len(v), -1) for a in at]; N = len(v); new, E, out = [], {}, []
    def cut(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: E[k] = N + len(new); t = d[k[0]] / (d[k[0]] - d[k[1]]); new.append((k[0], k[1], t))
        return E[k]
    for q, m in zip(f[s.any(1) & ~s.all(1)], s[s.any(1) & ~s.all(1)]):
        if m.sum() == 1: i = int(m.argmax()); a, b, c = q[i], q[(i + 1) % 3], q[(i + 2) % 3]; out.append((a, cut(a, b), cut(a, c)))
        else: i = int((~m).argmax()); a, b, c = q[i], q[(i + 1) % 3], q[(i + 2) % 3]; p, r = cut(a, b), cut(a, c); out += [(p, b, c), (p, c, r)]
    if new: n = np.array(new); i, j, t = n[:, 0].astype(int), n[:, 1].astype(int), n[:, 2:]; v = np.vstack([v, v[i] * (1 - t) + v[j] * t]); A = [np.vstack([a, a[i] * (1 - t) + a[j] * t]) for a in A]; full = np.vstack([full, np.array(out)])
    v, f, *A = compact(v, full, *A); return (v, np.array(f, 'i4'), *A)
def border(f):
    """directed border loops of a triangle mesh, longest first"""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); K = set(map(tuple, e.tolist())); nx = {a: b for a, b in K if (b, a) not in K}; L = []
    while nx:
        a = next(iter(nx)); l = [a]; b = nx.pop(a)
        while b != a and b in nx: l.append(b); b = nx.pop(b)
        L.append(l)
    return sorted(L, key=len, reverse=True)
