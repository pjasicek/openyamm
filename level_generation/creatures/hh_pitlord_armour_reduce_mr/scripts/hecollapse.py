#!/usr/bin/env python3
"""Chart-guarded half-edge collapse for the rigid parts (static analogue of the MM9 mpqem.py chart guard): every
output corner is a source vertex with its source UV, so nothing is re-sampled and no UV can leave its chart.

A collapse moves vertex u onto a neighbour v. Allowed only when
  - every face round u belongs to the group being cut (group borders, kept groups and open-boundary and non-manifold
    vertices never move; a boundary vertex of a decimated group keeps its place exactly as with MeshLab's `selected`);
  - for each surviving face round u, v has a UV in that face's chart (u's UV island): seam vertices only slide along
    their seam, onto a vertex that carries the same pair of charts;
  - the link condition holds (manifold), no surviving face flips (rest normal dot >= 0.3) or degenerates, triangle
    quality does not drop below min(0.15, old);
  - every new UV triangle lies on its own chart's raster (2048 px, dilated 2 texels; 91 barycentric samples), the
    reduction_uv_audit test.
Cost: Garland-Heckbert plane quadrics (area weighted) of u and v evaluated at v, plus a UV-stretch term.
    library: collapse(d, gid, ratios) -> V, F, W, group   (d = dump.py arrays)"""
import heapq

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

K = 12
_i, _j = np.meshgrid(np.arange(K + 1), np.arange(K + 1))
_m = _i + _j <= K
BARY = np.stack([_i[_m], _j[_m], K - _i[_m] - _j[_m]], 1) / K
RES = 2048


def charts(F, W):
    """UV island id per face: faces sharing an edge with equal UVs on both ends are in one island."""
    nf = len(F)
    e = {}
    a, b = [], []
    for f in range(nf):
        for k in range(3):
            i, j = F[f, k], F[f, (k + 1) % 3]
            key = (min(i, j), max(i, j))
            uv = {i: tuple(np.round(W[f, k], 6)), j: tuple(np.round(W[f, (k + 1) % 3], 6))}
            if key in e:
                g, uvg = e[key]
                if uvg[i] == uv[i] and uvg[j] == uv[j]:
                    a.append(f); b.append(g)
            else:
                e[key] = (f, uv)
    n, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(nf, nf)), directed=False)
    return lab


def rasters(W, isl, dil=2):
    out = {}
    for c in np.unique(isl):
        im = Image.new('L', (RES, RES))
        d = ImageDraw.Draw(im)
        for t in W[isl == c]:
            d.polygon([tuple(p * RES) for p in t], fill=255)
        out[c] = ndimage.binary_dilation(np.asarray(im) > 0, iterations=dil)
    return out


def on_chart(mask, tri):
    p = BARY @ tri
    x = np.clip((p[:, 0] * RES).astype(int), 0, RES - 1)
    y = np.clip((p[:, 1] * RES).astype(int), 0, RES - 1)
    return bool(mask[y, x].all())


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def quality(p):
    a = np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))
    l2 = ((p[1] - p[0]) ** 2).sum() + ((p[2] - p[1]) ** 2).sum() + ((p[0] - p[2]) ** 2).sum()
    return 4 * np.sqrt(3) * a / max(l2, 1e-20)


def collapse(d, gid, ratios, stretch_w=0.02, lockv=None):
    V = d['verts'].astype(np.float64)
    F = d['faces'].astype(np.int64).copy()
    W = d['wuv'].astype(np.float64).copy()
    nf = len(F)
    isl = charts(F, W)
    masks = rasters(W, isl)
    alive = np.ones(nf, bool)
    vf = [set() for _ in range(len(V))]
    for f in range(nf):
        for v in F[f]:
            vf[v].add(f)
    # edge use counts -> boundary / non-manifold vertices are fixed
    ec = {}
    for f in range(nf):
        for k in range(3):
            i, j = F[f, k], F[f, (k + 1) % 3]
            key = (min(i, j), max(i, j))
            ec[key] = ec.get(key, 0) + 1
    fixed = np.zeros(len(V), bool)
    for (i, j), c in ec.items():
        if c != 2:
            fixed[i] = fixed[j] = True
    if lockv is not None:
        fixed[np.asarray(lockv, int)] = True
    # plane quadrics
    Q = np.zeros((len(V), 4, 4))
    for f in range(nf):
        p = V[F[f]]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        a = np.linalg.norm(n)
        if a < 1e-15:
            continue
        n /= a
        plane = np.append(n, -n @ p[0])
        q = np.outer(plane, plane) * a / 2
        for v in F[f]:
            Q[v] += q
    out_counts = {}
    for g, ratio in ratios.items():
        n_g = int((gid == g).sum())
        target = int(round(n_g * ratio))
        if ratio >= 1.0 or n_g == 0:
            continue

        def movable(u):
            return not fixed[u] and all(gid[f] == g for f in vf[u]) and len(vf[u]) > 0

        def neighbours(u):
            s = set()
            for f in vf[u]:
                s.update(F[f])
            s.discard(u)
            return s

        def uv_of(v, chart):
            for f in vf[v]:
                if isl[f] == chart:
                    k = int(np.where(F[f] == v)[0][0])
                    return W[f, k]
            return None

        def evaluate(u, v):
            """cost or None; also returns the new corner UVs per surviving face."""
            if fixed[u] or not movable(u):
                return None
            nu, nv = neighbours(u), neighbours(v)
            shared = [f for f in vf[u] if v in F[f]]
            if len(shared) != 2:
                return None
            opp = set()
            for f in shared:
                opp.update(F[f])
            opp -= {u, v}
            if (nu & nv) != opp:
                return None
            newuv = {}
            for f in vf[u]:
                if f in shared:
                    continue
                uv = uv_of(v, isl[f])
                if uv is None:
                    return None
                k = int(np.where(F[f] == u)[0][0])
                p_old = V[F[f]]
                p_new = p_old.copy()
                p_new[k] = V[v]
                n0 = np.cross(p_old[1] - p_old[0], p_old[2] - p_old[0])
                n1 = np.cross(p_new[1] - p_new[0], p_new[2] - p_new[0])
                l0, l1 = np.linalg.norm(n0), np.linalg.norm(n1)
                if l1 < 1e-12 or (n0 @ n1) < 0.3 * l0 * l1:
                    return None
                if quality(p_new) < min(0.15, quality(p_old)):
                    return None
                t = W[f].copy()
                t[k] = uv
                a0 = cross2(W[f, 1] - W[f, 0], W[f, 2] - W[f, 0])
                a1 = cross2(t[1] - t[0], t[2] - t[0])
                if a0 * a1 <= 0:
                    return None
                if not on_chart(masks[isl[f]], t):
                    return None
                newuv[f] = (k, uv)
            x = np.append(V[v], 1.0)
            cost = float(x @ (Q[u] + Q[v]) @ x) + stretch_w * float(np.sum((V[u] - V[v]) ** 2)) * 1e-3
            return cost, newuv

        heap = []
        stamp = np.zeros(len(V), int)

        def push(u):
            if not movable(u):
                return
            best = None
            for v in neighbours(u):
                r = evaluate(u, v)
                if r is not None and (best is None or r[0] < best[0]):
                    best = (r[0], v)
            if best:
                heapq.heappush(heap, (best[0], u, best[1], stamp[u]))

        for u in range(len(V)):
            if not fixed[u] and any(gid[f] == g for f in vf[u]):
                push(u)
        count = n_g
        while count > target and heap:
            cost, u, v, st = heapq.heappop(heap)
            if st != stamp[u] or not alive[list(vf[u])].all() if vf[u] else True:
                continue
            r = evaluate(u, v)
            if r is None:
                stamp[u] += 1
                push(u)
                continue
            _, newuv = r
            shared = [f for f in vf[u] if v in F[f]]
            for f in shared:
                alive[f] = False
                for w in F[f]:
                    vf[w].discard(f)
            for f, (k, uv) in newuv.items():
                F[f, k] = v
                W[f, k] = uv
                vf[v].add(f)
            vf[u] = set()
            Q[v] += Q[u]
            count -= len(shared)
            touched = {v} | neighbours(v)
            for w in touched:
                stamp[w] += 1
                push(w)
        out_counts[g] = (n_g, count)
    keep = np.where(alive)[0]
    used = np.unique(F[keep])
    remap = -np.ones(len(V), int)
    remap[used] = np.arange(len(used))
    return V[used], remap[F[keep]], W[keep], gid[keep], out_counts


def deviation(src_v, V, F, k=10):
    """Distance of every source vertex to the reduced surface (dense barycentric samples)."""
    from scipy.spatial import cKDTree
    tri = V[F]
    i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
    m = i + j <= k
    b = np.stack([i[m], j[m], k - i[m] - j[m]], 1) / k
    pts = np.einsum('sb,fbc->fsc', b, tri).reshape(-1, 3)
    return cKDTree(pts).query(src_v)[0]
