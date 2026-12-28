"""Hand-laid game meshes: bars whose rings sit where the curve bends, two-sided sheets, sliver check."""
from geo import *; from sdf import spline
def stations(c, k, bend=1.0):
    """k places along a dense curve, closer together where it bends"""
    d = np.diff(c[:, :3], axis=0); l = np.linalg.norm(d, axis=1); t = unit(d); a = np.r_[0, np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)), 0]; a = (a[1:] + a[:-1]) / 2; a = np.convolve(np.pad(a, 4, mode='edge'), np.ones(9) / 9, 'valid'); w = l / l.sum() + bend * a / (a.sum() + 1e-9); s = np.r_[0, np.cumsum(w)]; return np.interp(np.linspace(0, s[-1], k), s, np.arange(len(c)))
def bar(p, r, k, m, up, flat=1., bend=1.0, turn=0., at=None, fat=1.0):
    """bar along the spline p with radii r (one per point): k rings of m points; at: fixed shares of the length instead"""
    c = spline(np.c_[np.asarray(p, float), np.broadcast_to(np.asarray(r, float), len(p))], 160)
    if at is None: q = stations(c, k, bend)
    else: s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1))]; q = np.interp(np.asarray(at) * s[-1], s, np.arange(len(c)))
    c = np.array([np.interp(q, np.arange(160), c[:, i]) for i in range(4)]).T; x = c[:, :3]; t = unit(np.gradient(x, axis=0)); t[1:-1] = unit(unit(x[1:-1] - x[:-2]) + unit(x[2:] - x[1:-1])); up = np.asarray(up, float); o = unit(np.broadcast_to(up, x.shape) if up.ndim < 2 else up); o = unit(o - t * (o * t).sum(1)[:, None]); b = np.cross(t, o); g = math.sqrt(2 * math.pi / (m * math.sin(2 * math.pi / m))) * fat; V = np.array([[x[i] + (o[i] * math.cos(a) * flat + b[i] * math.sin(a)) * c[i, 3] * g for a in 2 * math.pi * (np.arange(m) + turn) / m] for i in range(len(x))]); return outward(rings(V, caps=(True, True)))
def sheet(G, t, nu, nv, ulist=None, vlist=None):
    """closed two-sided plate from a dense grid (k, n, 3) with half thickness t(k, n): nv x nu points"""
    k, n = G.shape[:2]; I = np.linspace(0, k - 1, nv).round().astype(int) if vlist is None else np.round(np.asarray(vlist) * (k - 1)).astype(int); J = np.linspace(0, n - 1, nu).round().astype(int) if ulist is None else np.round(np.asarray(ulist) * (n - 1)).astype(int); du, dv = np.gradient(G, axis=1), np.gradient(G, axis=0); N = unit(np.cross(du, dv)); nv, nu = len(I), len(J)
    A = np.array([[G[i, j] + N[i, j] * t[i, j] for j in J] for i in I]).reshape(-1, 3); B = np.array([[G[i, j] - N[i, j] * t[i, j] for j in J] for i in I]).reshape(-1, 3); e = nu * nv; f = []
    for i in range(nv - 1):
        for j in range(nu - 1): a, b, c, d = i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j; q = [(a, b, c), (a, c, d)] if np.linalg.norm(A[a] - A[c]) < np.linalg.norm(A[b] - A[d]) else [(a, b, d), (b, c, d)]; f += q + [(z + e, y + e, x + e) for x, y, z in q]
    rim = [j for j in range(nu)] + [i * nu + nu - 1 for i in range(1, nv)] + [(nv - 1) * nu + j for j in range(nu - 2, -1, -1)] + [i * nu for i in range(nv - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]): f += [(b, a, a + e), (b, a + e, b + e)]
    return outward((np.vstack([A, B]), np.array(f)))
def slivers(v, f, deg=8.):
    p = v[f]; a = []
    for i in range(3): x, y = unit(p[:, (i + 1) % 3] - p[:, i]), unit(p[:, (i + 2) % 3] - p[:, i]); a.append(np.degrees(np.arccos(np.clip((x * y).sum(1), -1, 1))))
    return np.min(a, 0) < deg
def low(F, n, q=None, edge=.0032):
    """one closed game mesh of the whole sculpted form: even remeshing first, then thinning"""
    import pymeshlab as ml
    v, f = F.mesh(); f = tri(f); v, f = biggest(v, f); ms = ml.MeshSet(verbose=False); ms.add_mesh(ml.Mesh(v, f.astype(np.int32))); ms.apply_coord_taubin_smoothing(stepsmoothnum=6); ms.meshing_isotropic_explicit_remeshing(targetlen=ml.PureValue(edge), iterations=6); m = ms.current_mesh(); a, b = m.vertex_matrix().copy(), m.face_matrix().copy()
    lv, lf = thin(a, b, n, None if q is None else q(a), planar=False); return grow((v, f), lv, lf)

def wrap(F, C, up, m, ends=(.55, .55), plane=None, reach=.05, first=False, more=((), ())):
    """clean rings laid on the sculpted form: from every centre C[i] m rays go out to the outermost (first: nearest) skin of the field; ends: unused; more: extra rings before and after, (distance along the plane's normal, size) of the first or last ring"""
    from scipy.ndimage import map_coordinates
    C = np.asarray(C, float); t = unit(np.gradient(C, axis=0)) if plane is None else np.broadcast_to(unit(np.asarray(plane, float)), C.shape); up = np.asarray(up, float); s = np.linspace(0, reach, 260); R = []
    for c, d in zip(C, t):
        o = unit(up - d * (up @ d)); b = np.cross(d, o); r = []
        for q in 2 * math.pi * (np.arange(m) + .5) / m:
            w = o * math.cos(q) + b * math.sin(q); e = map_coordinates(F.d, ((c + s[:, None] * w - F.lo) / F.h).T, order=1, mode='nearest'); i = np.flatnonzero((e[:-1] <= 0) & (e[1:] > 0)); assert len(i), ('no skin', c, w)
            i = i[0 if first else -1]; r.append(c + w * (s[i] + (s[1] - s[0]) * e[i] / (e[i] - e[i + 1])))
        R.append(r)
    R = np.array(R); g = math.sqrt(2 * math.pi / (m * math.sin(2 * math.pi / m))); c = R.mean(1, keepdims=True); R = c + (R - c) * (1 + (g - 1) * .8); mv = lambda r, a, k: r.mean(0) + (r - r.mean(0)) * k + unit(np.asarray(plane, float)) * a; R = [mv(R[0], a, k) for a, k in more[0]] + list(R) + [mv(R[-1], a, k) for a, k in more[1]]; return outward(rings(list(R), caps=(True, True)))
def shell(F, c, A, m, lat, reach=.03, fat=1.06):
    """rounded stone laid on the sculpted form: rays from c, in rows of m at the heights lat (degrees) about A's third axis, and one to each pole"""
    from scipy.ndimage import map_coordinates
    c = np.asarray(c, float); s = np.linspace(0, reach, 240); A = np.asarray(A, float)
    def hit(w): e = map_coordinates(F.d, ((c + s[:, None] * w - F.lo) / F.h).T, order=1, mode='nearest'); i = np.flatnonzero((e[:-1] <= 0) & (e[1:] > 0)); assert len(i), 'no skin'; i = i[-1]; return c + w * (s[i] + (s[1] - s[0]) * e[i] / (e[i] - e[i + 1])) * fat
    R = [[hit(A @ np.array([math.cos(l) * math.cos(q), math.cos(l) * math.sin(q), math.sin(l)])) for q in 2 * math.pi * (np.arange(m) + .5 * (k % 2)) / m] for k, l in enumerate(np.radians(lat))]; n = len(R) * m; f = []
    for k in range(len(R) - 1):
        for j in range(m): a, b, d, e = k * m + j, k * m + (j + 1) % m, (k + 1) * m + j, (k + 1) * m + (j + 1) % m; f += [(a, b, d), (b, e, d)] if k % 2 == 0 else [(a, b, e), (a, e, d)]
    t = (len(R) - 1) * m; f += [((j + 1) % m, j, n) for j in range(m)] + [(t + j, t + (j + 1) % m, n + 1) for j in range(m)]
    return outward((np.vstack([np.concatenate(R), [hit(-A[:, 2]), hit(A[:, 2])]]), np.array(f)))
