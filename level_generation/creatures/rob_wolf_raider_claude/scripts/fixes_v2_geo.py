"""Plain numpy mesh helpers for the fixes v2 stage (imported offline and inside Blender): polygon lists, triangles,
edge use counts, boundary loops, ray casts against triangles, skinning from the diag dumps."""
import numpy as np


def polys(lv, tot):
    off = np.concatenate([[0], np.cumsum(tot)])
    return [np.asarray(lv[off[i]:off[i + 1]]) for i in range(len(tot))]


def tris_of(plist, sel=None):
    out, owner = [], []
    for i, p in enumerate(plist):
        if sel is not None and not sel[i]:
            continue
        for k in range(1, len(p) - 1):
            out.append((p[0], p[k], p[k + 1]))
            owner.append(i)
    return np.array(out, np.int64).reshape(-1, 3), np.array(owner, np.int64)


def edge_use(plist, sel=None):
    """{(a, b) sorted: count} over the selected polygons, and the directed half-edges {(a, b): polygon}."""
    cnt, half = {}, {}
    for i, p in enumerate(plist):
        if sel is not None and not sel[i]:
            continue
        for a, b in zip(p, np.roll(p, -1)):
            a, b = int(a), int(b)
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
            half[(a, b)] = i
    return cnt, half


def topo_counts(plist, sel=None):
    cnt, _ = edge_use(plist, sel)
    return {'edges': len(cnt), 'boundary_edges': sum(1 for c in cnt.values() if c == 1),
            'non_manifold_edges': sum(1 for c in cnt.values() if c > 2)}


def boundary_loops(plist, sel=None):
    """Boundary loops as vertex cycles following the faces' own half-edge direction (a -> b of the face that owns the
    edge). Non-manifold branch points are cut where they happen (each cycle then ends where it can no longer go)."""
    cnt, half = edge_use(plist, sel)
    nxt = {}
    for (a, b), f in half.items():
        if cnt[(min(a, b), max(a, b))] == 1:
            nxt.setdefault(a, []).append(b)
    used = set()
    loops = []
    for a0 in list(nxt):
        for b0 in nxt[a0]:
            if (a0, b0) in used:
                continue
            loop = [a0]
            a, b = a0, b0
            while (a, b) not in used:
                used.add((a, b))
                loop.append(b)
                cand = [c for c in nxt.get(b, []) if (b, c) not in used]
                if not cand:
                    break
                a, b = b, cand[0]
            if loop[-1] == loop[0]:
                loop = loop[:-1]
            loops.append(loop)
    return loops


def face_normals(V, T):
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)


def ray_hits(O, Dv, V, T, tmax=1e9, skip=None, chunk=64):
    """First hit distance of each ray (O[i], Dv[i]) against triangles (V, T); inf when none. skip[i]: a set of
    triangle indices to ignore for ray i (its own faces)."""
    A, B, Cc = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    e1, e2 = B - A, Cc - A
    out = np.full(len(O), np.inf)
    hit_tri = np.full(len(O), -1)
    for s in range(0, len(O), chunk):
        o = O[s:s + chunk, None, :]
        d = Dv[s:s + chunk, None, :]
        p = np.cross(d, e2[None])
        det = np.einsum('ijk,jk->ij', p, e1)
        ok = np.abs(det) > 1e-14
        inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        tv = o - A[None]
        u = np.einsum('ijk,ijk->ij', tv, p) * inv
        q = np.cross(tv, e1[None])
        v = np.einsum('ijk,ijk->ij', d, q) * inv
        t = np.einsum('ijk,jk->ij', q, e2) * inv
        good = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-7) & (t < tmax)
        if skip is not None:
            for r in range(good.shape[0]):
                sk = skip[s + r]
                if sk:
                    good[r, list(sk)] = False
        t = np.where(good, t, np.inf)
        k = t.argmin(1)
        out[s:s + chunk] = t[np.arange(len(k)), k]
        hit_tri[s:s + chunk] = np.where(np.isfinite(out[s:s + chunk]), k, -1)
    return out, hit_tri


def winding(pts, V, T, chunk=48):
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


def closest_on_tris(P, V, T, chunk=32):
    """Closest point on the triangle set for each point: (distance, closest point, triangle)."""
    P = np.asarray(P, float)
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    best_d = np.full(len(P), np.inf)
    best_p = np.zeros((len(P), 3))
    best_t = np.full(len(P), -1)
    for s in range(0, len(P), chunk):
        p = P[s:s + chunk, None, :]
        q = _closest_point_triangle(p, A[None], B[None], C[None])
        d = np.linalg.norm(q - p, axis=2)
        k = d.argmin(1)
        r = np.arange(len(k))
        best_d[s:s + chunk] = d[r, k]
        best_p[s:s + chunk] = q[r, k]
        best_t[s:s + chunk] = k
    return best_d, best_p, best_t


def _closest_point_triangle(p, a, b, c):
    """Ericson's closest point on triangle, broadcast over (n, m)."""
    ab, ac, ap = b - a, c - a, p - a
    d1 = np.einsum('...k,...k->...', ab, ap)
    d2 = np.einsum('...k,...k->...', ac, ap)
    bp = p - b
    d3 = np.einsum('...k,...k->...', ab, bp)
    d4 = np.einsum('...k,...k->...', ac, bp)
    cp = p - c
    d5 = np.einsum('...k,...k->...', ab, cp)
    d6 = np.einsum('...k,...k->...', ac, cp)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    shape = np.broadcast(d1, d2).shape
    res = np.zeros(shape + (3,))
    done = np.zeros(shape, bool)

    def put(mask, val):
        nonlocal res, done
        m = mask & ~done
        res = np.where(m[..., None], val, res)
        done |= m

    A_ = np.broadcast_to(a, shape + (3,))
    B_ = np.broadcast_to(b, shape + (3,))
    C_ = np.broadcast_to(c, shape + (3,))
    put((d1 <= 0) & (d2 <= 0), A_)
    put((d3 >= 0) & (d4 <= d3), B_)
    with np.errstate(divide='ignore', invalid='ignore'):
        v = np.where((d1 - d3) != 0, d1 / (d1 - d3), 0)
        put((vc <= 0) & (d1 >= 0) & (d3 <= 0), A_ + v[..., None] * ab)
        put((d6 >= 0) & (d5 <= d6), C_)
        w = np.where((d2 - d6) != 0, d2 / (d2 - d6), 0)
        put((vb <= 0) & (d2 >= 0) & (d6 <= 0), A_ + w[..., None] * ac)
        w2 = np.where(((d4 - d3) + (d5 - d6)) != 0, (d4 - d3) / ((d4 - d3) + (d5 - d6)), 0)
        put((va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0), B_ + w2[..., None] * (C_ - B_))
        den = va + vb + vc
        den = np.where(den != 0, den, 1)
        vv, ww = vb / den, vc / den
    put(np.ones(shape, bool), A_ + vv[..., None] * ab + ww[..., None] * ac)
    return res


class Skin:
    """Linear blend skinning of the diag dump (rig_v1.npz + poses_v1.npz) in Blender axes."""

    def __init__(self, rig, poses):
        self.co = rig['co']
        self.bones = [str(b) for b in poses['bone_names']]
        self.bi = {b: i for i, b in enumerate(self.bones)}
        self.inv_rest = np.linalg.inv(poses['matrix_local'])
        n = len(self.co)
        self.Wd = np.zeros((n, len(self.bones)))
        names = [str(x) for x in rig['vg_names']]
        for v, g, w in zip(rig['w_v'], rig['w_g'], rig['w_w']):
            nm = names[g]
            if nm in self.bi:
                self.Wd[v, self.bi[nm]] = w
        self.poses = poses

    def mats(self, action, f):
        return self.poses['act_' + action][f] @ self.inv_rest

    def frames(self, action):
        return len(self.poses['act_' + action])

    def pose(self, S, rows=None, W=None, X=None):
        X = self.co if X is None else X
        Wd = self.Wd if W is None else W
        rows = np.arange(len(X)) if rows is None else rows
        Ph = np.c_[X[rows], np.ones(len(rows))]
        out = np.zeros((len(rows), 3))
        Ws = Wd[rows]
        for k in np.nonzero(Ws.any(0))[0]:
            out += Ws[:, k, None] * (Ph @ S[k].T)[:, :3]
        return out
