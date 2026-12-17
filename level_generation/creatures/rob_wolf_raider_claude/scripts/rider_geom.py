"""Geometry helpers for the rider rig (plain numpy, imported by the offline scripts and by Blender scripts):
the rider dump, plane sections split into closed loops, line fits and closest points between lines, generalised
winding numbers. Never run on its own."""
import os

import numpy as np

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def p(*parts):
    return os.path.join(N, *parts)


def load_dump(path=None):
    d = np.load(path or p('work', 'rider_dump_v1.npz'), allow_pickle=False)
    return {k: d[k] for k in d.files}


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def section(V, T, origin, normal):
    """Closed loops of the triangle mesh (V, T) cut by the plane (origin, normal). Returns a list of dicts with
    'pts' (ordered points), 'centroid' (perimeter-weighted), 'perimeter', 'radius' (perimeter / 2 pi), 'closed'."""
    n = unit(normal)
    s = (V - origin) @ n
    sv = s[T]
    cross = (sv.min(1) < 0) & (sv.max(1) > 0)
    segs = []
    for tri, st in zip(T[cross], sv[cross]):
        ends = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (st[a] < 0) != (st[b] < 0):
                ia, ib = tri[a], tri[b]
                t = st[a] / (st[a] - st[b])
                key = (min(ia, ib), max(ia, ib))
                ends.append((key, V[ia] + (V[ib] - V[ia]) * t))
        if len(ends) == 2:
            segs.append(ends)
    adj = {}
    pos = {}
    for (ka, pa), (kb, pb) in segs:
        adj.setdefault(ka, []).append(kb)
        adj.setdefault(kb, []).append(ka)
        pos[ka], pos[kb] = pa, pb
    seen = set()
    loops = []
    for start in adj:
        if start in seen:
            continue
        order = [start]
        seen.add(start)
        cur = start
        while True:
            nxt = next((k for k in adj[cur] if k not in seen), None)
            if nxt is None:
                break
            order.append(nxt)
            seen.add(nxt)
            cur = nxt
        closed = start in adj[cur] and len(order) > 2
        P = np.array([pos[k] for k in order])
        if len(P) < 3:
            continue
        Q = np.vstack([P, P[:1]]) if closed else P
        seg = np.linalg.norm(np.diff(Q, axis=0), axis=1)
        mids = (Q[1:] + Q[:-1]) / 2
        per = float(seg.sum())
        cen = (mids * seg[:, None]).sum(0) / max(per, 1e-12)
        loops.append({'pts': P, 'centroid': cen, 'perimeter': per, 'radius': per / (2 * np.pi), 'closed': closed})
    return loops


def fit_line(P, w=None):
    """Least-squares line through points: (centroid, unit direction)."""
    P = np.asarray(P, float)
    w = np.ones(len(P)) if w is None else np.asarray(w, float)
    c = (P * w[:, None]).sum(0) / w.sum()
    U = np.linalg.svd((P - c) * np.sqrt(w)[:, None])[2]
    return c, U[0]


def closest_between_lines(p1, d1, p2, d2):
    """Midpoint of the closest approach of two lines, and the gap between them."""
    d1, d2 = unit(d1), unit(d2)
    r = p1 - p2
    a, b, c = d1 @ d1, d1 @ d2, d2 @ d2
    d, e = d1 @ r, d2 @ r
    den = a * c - b * b
    if abs(den) < 1e-9:
        return (p1 + p2) / 2, float(np.linalg.norm(np.cross(r, d1)))
    s = (b * e - c * d) / den
    t = (a * e - b * d) / den
    q1, q2 = p1 + d1 * s, p2 + d2 * t
    return (q1 + q2) / 2, float(np.linalg.norm(q1 - q2))


def winding(pts, V, T, chunk=48):
    """Generalised winding number of points against triangles (V, T): ~1 inside a closed surface, ~0 outside,
    robust to small holes."""
    pts = np.asarray(pts, float)
    out = np.zeros(len(pts))
    A0, B0, C0 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    for s in range(0, len(pts), chunk):
        P = pts[s:s + chunk, None, :]
        A, B, C = A0[None] - P, B0[None] - P, C0[None] - P
        a, b, c = (np.linalg.norm(x, axis=2) for x in (A, B, C))
        det = np.einsum('ijk,ijk->ij', A, np.cross(B, C))
        den = a * b * c + np.einsum('ijk,ijk->ij', A, B) * c + np.einsum('ijk,ijk->ij', B, C) * a \
            + np.einsum('ijk,ijk->ij', C, A) * b
        out[s:s + chunk] = (2 * np.arctan2(det, den)).sum(1) / (4 * np.pi)
    return out


def point_tri_distance(P, V, T):
    """Unsigned distance from each point to the nearest triangle (brute force over triangles in chunks)."""
    P = np.asarray(P, float)
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    best = np.full(len(P), np.inf)
    for s in range(0, len(P), 64):
        X = P[s:s + 64, None, :]
        d = _tri_dist(X, A[None], B[None], C[None])
        best[s:s + 64] = d.min(1)
    return best


def point_tri_signed(P, V, T):
    """Signed distance to the nearest triangle: negative behind its face (the face normal, from the winding, points
    out). Works on open shells where winding numbers do not."""
    P = np.asarray(P, float)
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    nf = np.cross(B - A, C - A)
    nf /= np.maximum(np.linalg.norm(nf, axis=1, keepdims=True), 1e-20)
    out = np.empty(len(P))
    for s in range(0, len(P), 64):
        X = P[s:s + 64, None, :]
        Q = _tri_closest(X, A[None], B[None], C[None])
        d = np.linalg.norm(X - Q, axis=-1)
        k = d.argmin(1)
        r = np.arange(len(k))
        side = np.einsum('ij,ij->i', X[:, 0] - Q[r, k], nf[k])
        out[s:s + 64] = np.where(side < 0, -d[r, k], d[r, k])
    return out


def _tri_dist(X, A, B, C):
    return np.linalg.norm(X - _tri_closest(X, A, B, C), axis=-1)


def _tri_closest(X, A, B, C):
    # Ericson's closest point on triangle, vectorised
    AB, AC, AX = B - A, C - A, X - A
    d1, d2 = (AB * AX).sum(-1), (AC * AX).sum(-1)
    BX = X - B
    d3, d4 = (AB * BX).sum(-1), (AC * BX).sum(-1)
    CX = X - C
    d5, d6 = (AB * CX).sum(-1), (AC * CX).sum(-1)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-20, 1e-20, va + vb + vc)
    v = vb / den
    w = vc / den
    Q = A + AB * v[..., None] + AC * w[..., None]
    # regions
    m = (d1 <= 0) & (d2 <= 0)
    Q = np.where(m[..., None], A, Q)
    m = (d3 >= 0) & (d4 <= d3)
    Q = np.where(m[..., None], B, Q)
    m = (d6 >= 0) & (d5 <= d6)
    Q = np.where(m[..., None], C, Q)
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t = d1 / np.where(np.abs(d1 - d3) < 1e-20, 1e-20, d1 - d3)
    Q = np.where(m[..., None], A + AB * t[..., None], Q)
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t = d2 / np.where(np.abs(d2 - d6) < 1e-20, 1e-20, d2 - d6)
    Q = np.where(m[..., None], A + AC * t[..., None], Q)
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    t = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < 1e-20, 1e-20, (d4 - d3) + (d5 - d6))
    Q = np.where(m[..., None], B + (C - B) * t[..., None], Q)
    return Q


def components(nv, edges):
    """Connected components over edges: label per vertex."""
    parent = np.arange(nv)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    return np.array([find(i) for i in range(nv)])
