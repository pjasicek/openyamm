"""T2R face graft: a small quadric-error half-edge-collapse decimator (Garland-Heckbert quadrics, the surviving vertex
keeps its position, normal and UV), for the few-hundred-triangle face; no MeshLab slot needed.

decimate(V, N, UV, T, target) -> V, N, UV, T (compacted). Vertices are welded by position first (the face's UV seams
are placeholders). Boundary edges get perpendicular constraint planes (weight `boundary_w`), so the open outline
and the eye openings keep their shape. A collapse is refused when it flips or squeezes a triangle (new normal
. old normal < 0.3, or a triangle with a min angle under ~6 degrees), breaks the link condition (non-manifold), or
moves a boundary vertex onto an interior one."""
import heapq

import numpy as np


def _plane_quadric(n, p):
    d = -n @ p
    v = np.array([n[0], n[1], n[2], d])
    return np.outer(v, v)


def decimate(V, N, UV, T, target, boundary_w=50.0):
    _, wid, = np.unique(V.round(7), axis=0, return_inverse=True)[:2]
    wid = wid.ravel()
    nv = wid.max() + 1
    first = np.full(nv, -1)
    first[wid[::-1]] = np.arange(len(wid))[::-1]
    P = V[first].astype(float)
    Nn = N[first]
    U = UV[first]
    F = [list(t) for t in wid[T]]
    F = [f for f in F if len(set(f)) == 3]
    alive = [True] * len(F)
    vf = [set() for _ in range(nv)]
    for i, f in enumerate(F):
        for v in f:
            vf[v].add(i)
    Q = np.zeros((nv, 4, 4))
    for f in F:
        a, b, c = P[f]
        n = np.cross(b - a, c - a)
        ar = np.linalg.norm(n)
        if ar < 1e-14:
            continue
        n /= ar
        q = _plane_quadric(n, a) * ar * 0.5
        for v in f:
            Q[v] += q
    # boundary edges
    ecount = {}
    for f in F:
        for k in range(3):
            e = tuple(sorted((f[k], f[(k + 1) % 3])))
            ecount[e] = ecount.get(e, 0) + 1
    bverts = set()
    for (a, b), cnt in ecount.items():
        if cnt == 1:
            bverts.update((a, b))
            fi = next(iter(vf[a] & vf[b]))
            f = F[fi]
            c = [x for x in f if x not in (a, b)][0]
            fn = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
            ev = P[b] - P[a]
            pn = np.cross(ev, fn)
            ln = np.linalg.norm(pn)
            if ln < 1e-14:
                continue
            pn /= ln
            q = _plane_quadric(pn, P[a]) * boundary_w * float(np.linalg.norm(ev)) ** 2
            Q[a] += q
            Q[b] += q
    vivid = [True] * nv

    def cost(u, v):
        # collapse u -> v (u removed): error of v's position under Q[u] + Q[v]
        if u in bverts and v not in bverts:
            return np.inf
        h = np.append(P[v], 1.0)
        return float(h @ (Q[u] + Q[v]) @ h)

    def neighbours(v):
        out = set()
        for fi in vf[v]:
            out.update(F[fi])
        out.discard(v)
        return out

    heap = []
    edges = set()
    for f in F:
        for k in range(3):
            edges.add(tuple(sorted((f[k], f[(k + 1) % 3]))))
    for a, b in edges:
        for u, v in ((a, b), (b, a)):
            heapq.heappush(heap, (cost(u, v), u, v))
    n_alive = len(F)

    def ok(u, v):
        if not (vivid[u] and vivid[v]) or v not in neighbours(u):
            return False
        shared = vf[u] & vf[v]
        common = neighbours(u) & neighbours(v)
        if len(common) != len(shared):
            return False
        for fi in vf[u] - shared:
            f = F[fi]
            old = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
            g = [v if x == u else x for x in f]
            new = np.cross(P[g[1]] - P[g[0]], P[g[2]] - P[g[0]])
            lo, ln = np.linalg.norm(old), np.linalg.norm(new)
            if ln < 1e-14 or lo < 1e-14 or old @ new / (lo * ln) < 0.3:
                return False
            e = [np.linalg.norm(P[g[(k + 1) % 3]] - P[g[k]]) for k in range(3)]
            if ln / (max(e) ** 2) < 0.1:          # sliver
                return False
        return True

    while n_alive > target and heap:
        c, u, v = heapq.heappop(heap)
        if not np.isfinite(c):
            break
        if not ok(u, v):
            continue
        if abs(c - cost(u, v)) > 1e-15 + 1e-6 * abs(c):
            heapq.heappush(heap, (cost(u, v), u, v))
            continue
        shared = vf[u] & vf[v]
        for fi in shared:
            alive[fi] = False
            for x in F[fi]:
                vf[x].discard(fi)
            n_alive -= 1
        for fi in list(vf[u]):
            F[fi] = [v if x == u else x for x in F[fi]]
            vf[v].add(fi)
        vf[u] = set()
        vivid[u] = False
        Q[v] += Q[u]
        if u in bverts:
            bverts.add(v)
        for w in neighbours(v):
            heapq.heappush(heap, (cost(v, w), v, w))
            heapq.heappush(heap, (cost(w, v), w, v))
    Fk = np.array([F[i] for i in range(len(F)) if alive[i]])
    # a collapse can leave two triangles on one vertex set (a back-to-back fin: the LOD0 face had one, which the
    # layout upload then dropped): remove both of an opposite-wound pair, the copy of a same-wound one
    groups = {}
    for i, t in enumerate(Fk):
        groups.setdefault(tuple(sorted(t)), []).append(i)
    drop = set()
    for ids in groups.values():
        if len(ids) < 2:
            continue
        a = list(Fk[ids[0]])
        for j in ids[1:]:
            b = list(Fk[j])
            k = b.index(a[0])
            if b[k:] + b[:k] == a:
                drop.add(j)
            else:
                drop.update((ids[0], j))
    if drop:
        Fk = Fk[[i for i in range(len(Fk)) if i not in drop]]
    used = np.unique(Fk)
    remap = np.full(nv, -1)
    remap[used] = np.arange(len(used))
    return P[used], Nn[used], U[used], remap[Fk]
