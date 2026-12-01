"""Exact point-to-triangle-mesh distances (candidates: the K nearest triangle centroids, plus a radius check)."""
import numpy as np
from scipy.spatial import cKDTree


def closest_on_triangles(p, a, b, c):
    """Closest points on triangles (a, b, c) to points p (all (n, 3)); returns points and barycentrics."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1)
    bp = p - b
    d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1)
    cp = p - c
    d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    n = len(p)
    bary = np.zeros((n, 3))
    denom = va + vb + vc
    denom = np.where(np.abs(denom) < 1e-30, 1e-30, denom)
    v = vb / denom
    w = vc / denom
    bary[:] = np.stack([1 - v - w, v, w], 1)
    # regions
    m = (d1 <= 0) & (d2 <= 0); bary[m] = [1, 0, 0]
    m2 = (d3 >= 0) & (d4 <= d3) & ~m; bary[m2] = [0, 1, 0]; m |= m2
    m2 = (d6 >= 0) & (d5 <= d6) & ~m; bary[m2] = [0, 0, 1]; m |= m2
    m2 = (vc <= 0) & (d1 >= 0) & (d3 <= 0) & ~m
    t = d1 / np.where(np.abs(d1 - d3) < 1e-30, 1e-30, d1 - d3)
    bary[m2] = np.stack([1 - t, t, 0 * t], 1)[m2]; m |= m2
    m2 = (vb <= 0) & (d2 >= 0) & (d6 <= 0) & ~m
    t = d2 / np.where(np.abs(d2 - d6) < 1e-30, 1e-30, d2 - d6)
    bary[m2] = np.stack([1 - t, 0 * t, t], 1)[m2]; m |= m2
    m2 = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0) & ~m
    den = (d4 - d3) + (d5 - d6)
    t = (d4 - d3) / np.where(np.abs(den) < 1e-30, 1e-30, den)
    bary[m2] = np.stack([0 * t, 1 - t, t], 1)[m2]
    q = bary[:, :1] * a + bary[:, 1:2] * b + bary[:, 2:] * c
    return q, bary


def closest(points, V, F, k=32, exact=True):
    """Distance, triangle index and barycentrics of the closest surface point of mesh (V, F) to each point."""
    tri = V[F]
    cent = tri.mean(1)
    rad = np.linalg.norm(tri - cent[:, None], axis=2).max(1)
    tree = cKDTree(cent)
    k = min(k, len(F))
    dc, cand = tree.query(points, k=k)
    best = np.full(len(points), np.inf)
    bt = np.zeros(len(points), int)
    bb = np.zeros((len(points), 3))
    for j in range(k):
        f = cand[:, j]
        q, bary = closest_on_triangles(points, tri[f, 0], tri[f, 1], tri[f, 2])
        d = np.linalg.norm(points - q, axis=1)
        better = d < best
        best[better], bt[better], bb[better] = d[better], f[better], bary[better]
    # a far point whose k candidates may miss the true nearest triangle: lower bound check
    miss = best > dc[:, -1] - rad.max()
    if exact and miss.any():
        for i in np.where(miss)[0]:
            q, bary = closest_on_triangles(np.repeat(points[i:i + 1], len(F), 0), tri[:, 0], tri[:, 1], tri[:, 2])
            d = np.linalg.norm(points[i] - q, axis=1)
            j = int(d.argmin())
            best[i], bt[i], bb[i] = d[j], j, bary[j]
    return best, bt, bb


def sample_surface(V, F, per_area=None, n=40000, seed=1):
    tri = V[F]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    rng = np.random.default_rng(seed)
    f = rng.choice(len(F), size=n, p=area / area.sum())
    r1, r2 = rng.random(n), rng.random(n)
    s = np.sqrt(r1)
    bary = np.stack([1 - s, s * (1 - r2), s * r2], 1)
    return (tri[f] * bary[:, :, None]).sum(1), f
