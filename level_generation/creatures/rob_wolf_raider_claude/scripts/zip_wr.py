"""Zip the wolf body's open barding slots (plain numpy; imported offline and inside Blender).

The Meshy wolf carries its barding plates as overlapping shingles: an outer plate whose rim is open lies 1-2 cm over an
inner sheet of the body. clean_wr.py deletes the inner sheet where it is fully hidden; what is left is a slot between
the plate's free rim and the rim of the deleted region, which opens into the body's inside when the two sides move
apart. zip_loops() closes every boundary loop of the selected faces with the minimum-area triangulation of the loop
(Liepa's dynamic programme, plus a fold penalty against the faces on the rim): a slot becomes a step strip from the
plate rim down to the body, a missing triangle becomes a triangle. Faces wound against the rim's own faces.

cover_trim() finds the body faces that still lie under a plate after the interior delete (a ray along the face normal
meets the plate within `reach`, all corners covered): deleting them first moves the body rim out to the plate's rim, so
the strip is a step and not a fold tucked under the plate.
"""
import numpy as np

import fixes_v2_geo as G


def tri_area(P, a, b, c):
    return 0.5 * np.linalg.norm(np.cross(P[b] - P[a], P[c] - P[a]))


def min_area_fill(P, loop, rim_normal=None, fold_w=0.0, edges=None):
    """Minimum-area triangulation of the closed polygon `loop` (vertex ids, in the order the new faces must run).
    rim_normal: {(a, b) edge of the loop as ordered: normal of the existing face on that edge}; a triangle on a loop
    edge whose normal turns more than 90 degrees from it pays fold_w * area extra. edges: existing mesh edges (sorted
    pairs) that no chord may repeat (it would make that edge non-manifold). Returns a list of triangles."""
    n = len(loop)
    if n < 3:
        return []
    if n == 3:
        return [tuple(loop)]
    L = np.asarray(loop)
    Wt = np.zeros((n, n))
    K = np.full((n, n), -1, int)
    banned = np.zeros((n, n), bool)
    if edges:
        for i in range(n):
            for j in range(i + 2, n):
                if not (i == 0 and j == n - 1):
                    banned[i, j] = (min(L[i], L[j]), max(L[i], L[j])) in edges
    for gap in range(2, n):
        for i in range(0, n - gap):
            j = i + gap
            best, bk = np.inf, -1
            for m in range(i + 1, j):
                if banned[i, m] or banned[m, j] or banned[i, j]:
                    continue
                a = tri_area(P, L[i], L[m], L[j])
                pen = 0.0
                if rim_normal is not None and fold_w > 0:
                    nt = np.cross(P[L[m]] - P[L[i]], P[L[j]] - P[L[i]])
                    for e in ((L[i], L[m]), (L[m], L[j]), (L[j], L[i])):
                        rn = rim_normal.get((int(e[0]), int(e[1])))
                        if rn is not None and nt @ rn < 0:
                            pen += fold_w * a
                c = Wt[i, m] + Wt[m, j] + a + pen
                if c < best:
                    best, bk = c, m
            Wt[i, j], K[i, j] = best, bk
    if not np.isfinite(Wt[0, n - 1]):
        return min_area_fill(P, loop, rim_normal, fold_w, None) if edges else []
    out = []
    st = [(0, n - 1)]
    while st:
        i, j = st.pop()
        if j - i < 2:
            continue
        m = K[i, j]
        out.append((int(L[i]), int(L[m]), int(L[j])))
        st.append((i, m))
        st.append((m, j))
    return out


def zip_loops(P, plist, sel, max_loop=400, fold_w=4.0):
    """New triangles closing every boundary loop of the selected polygons. Returns (triangles, per-loop report)."""
    loops = [s for lp in G.boundary_loops(plist, sel) for s in split_pinched(lp)]
    cnt, half = G.edge_use(plist, sel)
    edges = set(cnt)
    fn = {}
    for (a, b), f in half.items():
        p = P[plist[f]]
        q = np.roll(p, -1, axis=0)
        nrm = np.array([((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])).sum(), ((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])).sum(),
                        ((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1])).sum()])
        fn[(a, b)] = nrm / max(np.linalg.norm(nrm), 1e-15)
    tris, rep = [], []
    for lp in loops:
        if len(set(lp)) != len(lp):
            rep.append({'n': len(lp), 'skipped': 'repeated vertex'})
            continue
        if len(lp) > max_loop or len(lp) < 3:
            rep.append({'n': len(lp), 'skipped': 'too long' if len(lp) > max_loop else 'under 3 vertices',
                        'verts': [int(v) for v in lp]})
            continue
        # the loop runs along the rim faces' half-edges a -> b; the new faces run the other way (b -> a)
        rl = lp[::-1]
        rim_n = {}
        for k in range(len(rl)):
            a, b = rl[k], rl[(k + 1) % len(rl)]
            if (b, a) in fn:
                rim_n[(a, b)] = fn[(b, a)]
        t = min_area_fill(P, rl, rim_n, fold_w, edges)
        if not t:
            rep.append({'n': len(lp), 'skipped': 'no triangulation'})
            continue
        edges.update((min(x[i], x[(i + 1) % 3]), max(x[i], x[(i + 1) % 3])) for x in t for i in range(3))
        T = np.array(t)
        nt = G.face_normals(P, T)
        folds = 0
        for k in range(len(rl)):
            a, b = rl[k], rl[(k + 1) % len(rl)]
            for tr, nn in zip(t, nt):
                if a in tr and b in tr:
                    if (b, a) in fn and nn @ fn[(b, a)] < 0:
                        folds += 1
                    break
        E = np.concatenate([np.linalg.norm(P[T[:, i]] - P[T[:, (i + 1) % 3]], axis=1) for i in range(3)])
        rep.append({'n': len(lp), 'tris': len(t), 'area': round(float(sum(tri_area(P, *x) for x in t)), 5),
                    'max_edge': round(float(E.max()), 4), 'rim_folds': folds,
                    'centre': np.round(P[lp].mean(0), 3).tolist()})
        tris += t
    return tris, rep


def cover_trim(P, plist, sel, reach=0.05, align=0.3, need=2, iters=12):
    """Faces (among sel) lying under another layer of sel turned the same way (a shingle): of four rays along the face
    normal (from the centre and from the corners pulled 30 % toward it) at least `need` meet a selected face within
    reach whose normal agrees with the face's (dot > align; an armpit's leg faces the other way). Grown from the
    boundary rims, repeated on the trimmed set (a rim face may become exposed). Returns a boolean mask of faces to
    delete."""
    doomed = np.zeros(len(plist), bool)
    tested_clear = np.zeros(len(plist), bool)
    for _ in range(iters):
        cur = sel & ~doomed
        cnt, _ = G.edge_use(plist, cur)
        rimv = set()
        for (a, b), c in cnt.items():
            if c == 1:
                rimv.update((a, b))
        T, own = G.tris_of(plist, cur)
        FN = G.face_normals(P, T)
        cand = [i for i in np.nonzero(cur & ~tested_clear)[0] if any(int(v) in rimv for v in plist[i])]
        if not cand:
            break
        new = []
        for i in cand:
            nrm = FN[own == i].mean(0)
            nrm /= max(np.linalg.norm(nrm), 1e-15)
            pv = plist[i]
            c = P[pv].mean(0)
            O = np.vstack([c[None], P[pv[:3]] * 0.7 + c * 0.3]) + nrm * 1e-4
            skip = set(np.nonzero(np.isin(T, pv).any(1))[0].tolist())
            t, h = G.ray_hits(O, np.repeat(nrm[None], len(O), 0), P, T, tmax=reach, skip=[skip] * len(O))
            ok = np.isfinite(t) & (h >= 0)
            ok[ok] = FN[h[ok]] @ nrm > align
            if ok.sum() >= need:
                new.append(i)
            else:
                tested_clear[i] = True
        if not new:
            break
        doomed[new] = True
    return doomed


def split_pinched(loop):
    """Split a boundary cycle that passes a vertex twice into simple cycles."""
    out, stack = [], [list(loop)]
    while stack:
        lp = stack.pop()
        seen = {}
        cut = None
        for k, v in enumerate(lp):
            if v in seen:
                cut = (seen[v], k)
                break
            seen[v] = k
        if cut is None:
            out.append(lp)
            continue
        a, b = cut
        stack.append(lp[a:b])
        stack.append(lp[:a] + lp[b:])
    return [lp for lp in out if len(lp) >= 1]


def nonmanifold_faces(plist, sel):
    """Faces (among sel) on an edge that more than two selected faces use."""
    cnt, _ = G.edge_use(plist, sel)
    bad = {k for k, c in cnt.items() if c > 2}
    out = np.zeros(len(plist), bool)
    for i, p in enumerate(plist):
        if sel[i]:
            out[i] = any((min(int(a), int(b)), max(int(a), int(b))) in bad for a, b in zip(p, np.roll(p, -1)))
    return out


def orient(plist, P):
    """Consistent winding over manifold edges (breadth first), each connected part turned so its signed volume is
    positive (normals out). Returns (polygons, faces flipped against the input)."""
    n = len(plist)
    ef = {}
    for i, p in enumerate(plist):
        for a, b in zip(p, np.roll(p, -1)):
            ef.setdefault((min(int(a), int(b)), max(int(a), int(b))), []).append(i)
    flip = np.zeros(n, bool)
    seen = np.zeros(n, bool)
    comps = []
    for s in range(n):
        if seen[s]:
            continue
        seen[s] = True
        comp, st = [s], [s]
        while st:
            f = st.pop()
            p = plist[f][::-1] if flip[f] else plist[f]
            for a, b in zip(p.tolist(), np.roll(p, -1).tolist()):
                fs = ef[(min(a, b), max(a, b))]
                if len(fs) != 2:
                    continue
                g = fs[1] if fs[0] == f else fs[0]
                if seen[g]:
                    continue
                q = plist[g].tolist()
                flip[g] = (a, b) in set(zip(q, q[1:] + q[:1]))
                seen[g] = True
                st.append(g)
                comp.append(g)
        comps.append(comp)
    out = [p[::-1] if f else p for p, f in zip(plist, flip)]
    for comp in comps:
        vol = 0.0
        for i in comp:
            p = out[i]
            for k in range(1, len(p) - 1):
                vol += P[p[0]] @ np.cross(P[p[k]], P[p[k + 1]])
        if vol < 0:
            for i in comp:
                out[i] = out[i][::-1]
                flip[i] = ~flip[i]
    return out, flip


def plan(P, plist, sel, reach=0.05, fold_w=4.0, smooth_iters=3, P_bind=None, smooth_cap=0.01):
    """The whole repair of the selected faces (the wolf body): trim the faces still under a plate and the faces on
    non-manifold edges, zip every boundary loop, make the winding consistent and outward, smooth the rim vertices.
    P: positions the topology is decided in (fit space before the head ICP); P_bind: positions to smooth (the bind).
    Returns a dict: polys (the body's final polygons, input vertex ids), trimmed (input face mask), new_tris,
    flipped, rim_verts, P_smooth (P_bind or P with the rim vertices smoothed), report."""
    rep = {'before': G.topo_counts(plist, sel)}
    trim = cover_trim(P, plist, sel, reach=reach) if reach > 0 else np.zeros(len(plist), bool)
    nmf = nonmanifold_faces(plist, sel & ~trim)
    rep['trimmed_under_plate'] = int(trim.sum())
    rep['trimmed_non_manifold'] = int(nmf.sum())
    extra = np.zeros(len(plist), bool)
    for rnd in range(5):
        keep = sel & ~trim & ~nmf & ~extra
        tris, loops = zip_loops(P, plist, keep, fold_w=fold_w)
        body = [plist[i] for i in np.nonzero(keep)[0]] + [np.array(t) for t in tris]
        cnt, _ = G.edge_use(body)
        bad = {v for k, c in cnt.items() if c != 2 for v in k}
        if not bad:
            break
        # an open or over-used edge left (a pinch where two loops touch): drop the original faces at it, re-zip
        hit = [i for i in np.nonzero(keep)[0] if any(int(v) in bad for v in plist[i])]
        extra[hit] = True
    rep['trimmed_at_pinches'] = int(extra.sum())
    rep['zip_rounds'] = rnd + 1
    rep['after_trim'] = G.topo_counts(plist, keep)
    rep['loops'] = loops
    nmf = nmf | extra
    nkeep = int(keep.sum())
    body, flipm = orient(body, P)
    flipped = int(flipm[:nkeep].sum())
    rep['flipped_by_orient'] = {'original_faces': flipped, 'zip_faces': int(flipm[nkeep:].sum())}
    rep['after_zip'] = G.topo_counts(body)
    rim = sorted(set(int(v) for t in tris for v in t))
    P0 = P if P_bind is None else P_bind
    newm = np.zeros(len(body), bool)
    newm[nkeep:] = True
    rep['folds_before_smooth'] = folds(P0, body, newm)
    Q = smooth(P0, body, rim, iters=smooth_iters, cap=smooth_cap)
    rep['folds_after_smooth'] = folds(Q, body, newm)
    rep['smooth_move_max'] = float(np.linalg.norm(Q - P0, axis=1).max())
    return {'polys': body, 'trimmed': trim | nmf, 'new_tris': tris, 'flipped': flipped, 'rim_verts': rim,
            'P_smooth': Q, 'report': rep}


def folds(P, plist, new_mask, dot=-0.5):
    """Edges where a new (zip) face meets another face turned back over it (normals' dot below `dot`): a fold that
    shows a back face. Returns the count."""
    T = np.array([p[:3] for p in plist]) if all(len(p) == 3 for p in plist) else None
    FN = []
    for p in plist:
        q = P[p]
        r = np.roll(q, -1, axis=0)
        nrm = np.array([((q[:, 1] - r[:, 1]) * (q[:, 2] + r[:, 2])).sum(), ((q[:, 2] - r[:, 2]) * (q[:, 0] + r[:, 0])).sum(),
                        ((q[:, 0] - r[:, 0]) * (q[:, 1] + r[:, 1])).sum()])
        FN.append(nrm / max(np.linalg.norm(nrm), 1e-15))
    FN = np.array(FN)
    ef = {}
    for i, p in enumerate(plist):
        for a, b in zip(p.tolist(), np.roll(p, -1).tolist()):
            ef.setdefault((min(a, b), max(a, b)), []).append(i)
    n = 0
    for fs in ef.values():
        if len(fs) == 2 and (new_mask[fs[0]] or new_mask[fs[1]]) and FN[fs[0]] @ FN[fs[1]] < dot:
            n += 1
    del T
    return n


def smooth(P, plist, verts, iters=3, lam=0.5, cap=0.01):
    """Laplacian smoothing of the given vertices over the polygons' edges (the others stay); no vertex moves more
    than cap from where it started."""
    nb = {}
    for p in plist:
        for a, b in zip(p.tolist(), np.roll(p, -1).tolist()):
            nb.setdefault(a, set()).add(b)
            nb.setdefault(b, set()).add(a)
    Q = P.copy()
    vs = [v for v in verts if v in nb]
    for _ in range(iters):
        new = Q.copy()
        for v in vs:
            new[v] = Q[v] + lam * (Q[list(nb[v])].mean(0) - Q[v])
            d = new[v] - P[v]
            ln = np.linalg.norm(d)
            if ln > cap:
                new[v] = P[v] + d * (cap / ln)
        Q = new
    return Q
