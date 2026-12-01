#!/usr/bin/env python3
"""Copied 2026-12-01 from hh_tyrant_armour_reduce_mr/scripts/qem.py for Skeleton A's helm and shield attachments
(xeen_ske_reduce_claude). Changes: the part is any GLB primitive (--glb, --prim), work files go to this project's
work/rigid/, and the groups are connected components named by size rank on the command line (--rank name=0,1,...;
components of at most --small faces form the group 'small'; the largest is 'main' unless named).

Half-edge collapse of a rigid part's LOD0 with exact source vertices, seam slides, a chart guard and a distance
guard (the rigid, rest-pose cut-down of the MM9 reductions' mpqem.py; run with lod_repair_claude/venv/bin/python).

Why not the MeshLab texture collapse: on the Meshy PartUV layouts of these parts (about 100 charts each) it placed new
UVs off the painted charts on 8 % of the reduced faces (candidate a, helm: 139 of 1,771; the audit's baseline is 0) and
cut spikes by 5 % of the part's length; error-lock rounds only moved the error elsewhere.

Every output corner is a glTF vertex of the source LOD0 (position, UV and normal exact): a collapse moves topological
vertex u onto a neighbour v, and each glTF vertex (UV wedge) of u is replaced by the wedge of v that shares a face with
it. A seam vertex may only slide along its seam (every wedge of u needs such a partner); an open-boundary vertex only
along its boundary; vertices of non-manifold edges, of kept faces and on group borders do not move.
Cost: area-weighted plane quadrics plus boundary planes (x BW), evaluated at v. Checks per collapse: link condition,
no normal flip (dot >= 0.3), no UV flip, triangle quality not below min(0.15, old), the chart guard (each changed
face's UV triangle on its own source chart: reduction_uv_audit.Charts.test, dilation 2, frac 0.02), and the distance
guard (every source vertex removed into the fan, and samples of the new fan faces, within DMAX of the other surface).

    qem.py <part> <tag> --dmax <% of longest dimension> [group=ratio ...]
        -> work/<part>_<tag>_q.npz (faces: glTF vertex indices into the source LOD0), work/<part>_<tag>_q.json"""
import argparse
import heapq
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared'))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
import glb_pose  # noqa: E402
from meshdist import closest, closest_on_triangles  # noqa: E402
from reduction_uv_audit import Charts  # noqa: E402

P = HERE.parent
W = P / 'work' / 'rigid'
BW = 4.0


def lod0(path, prim=0):
    g = glb_pose.Glb(path)
    pr = g.json['meshes'][0]['primitives'][prim]
    a = pr['attributes']
    return (g.accessor(a['POSITION']).astype(float), g.accessor(a['NORMAL']).astype(float),
            g.accessor(a['TEXCOORD_0']).astype(float), g.accessor(pr['indices']).astype(int).reshape(-1, 3))


def weld(P):
    key = np.round(P / 1e-6).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return first, inv.reshape(-1)


class G:
    """component groups by size rank: set from the command line in main()"""
    SMALL = 0
    RANKED = []
    RATIOS = {}

    @staticmethod
    def groups(part, V, F):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
        adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V), len(V)))
        _, lab = connected_components(adj, directed=False)
        flab = lab[F[:, 0]]
        sizes = np.bincount(flab)
        rank = np.empty(len(sizes), int)
        rank[np.argsort(-sizes, kind='stable')] = np.arange(len(sizes))
        fr = rank[flab]
        names = ['small', 'main'] + [n for n, _ in G.RANKED]
        g = np.where(sizes[flab] <= G.SMALL, 0, 1)
        for i, (name, ranks) in enumerate(G.RANKED):
            g[np.isin(fr, ranks)] = 2 + i
        return g, names


def plane_quadric(p0, n, w):
    d = -float(n @ p0)
    v = np.append(n, d)
    return w * np.outer(v, v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('part')
    ap.add_argument('tag')
    ap.add_argument('--glb', required=True)
    ap.add_argument('--prim', type=int, default=0)
    ap.add_argument('--small', type=int, default=0, help='components of at most this many faces: group small')
    ap.add_argument('--rank', action='append', default=[], help='name=r0,r1 (component size ranks, 0 = largest)')
    ap.add_argument('--dmax', type=float, required=True)
    ap.add_argument('--dmax-group', action='append', default=[], help='group=pct')
    ap.add_argument('--start', help='start from an earlier qem.py result (npz) instead of the source LOD0 (LOD1)')
    ap.add_argument('--all', type=float, help='ratio for every group not named in the ratio arguments')
    ap.add_argument('--tip-deg', type=float, default=200.0,
                    help='interior vertices whose corner angles sum to less than this (spike and tooth tips) are kept')
    ap.add_argument('--keep', help='json {part: [topological vertex indices]} of vertices that must not move '
                    '(low_vertices.py: the lowest point of every clip frame)')
    ap.add_argument('ratio', nargs='*')
    a = ap.parse_args()
    part = a.part
    G.SMALL = a.small
    G.RANKED = [(kv.split('=')[0], [int(x) for x in kv.split('=')[1].split(',')]) for kv in a.rank]
    W.mkdir(parents=True, exist_ok=True)
    ratios = dict(G.RATIOS.get(part, {})) if a.all is None else {}
    for kv in a.ratio:
        k, v = kv.split('=')
        ratios[k] = float(v)

    PG, NG, UG, T = lod0(a.glb, a.prim)
    first, w = weld(PG)                 # w: glTF vertex -> topological vertex
    V = PG[first]
    FT = w[T]                            # topological faces (updated by the collapses)
    FT0 = FT.copy()                      # the source surface for the distance guard
    nt, nf = len(V), len(T)
    L = float(np.ptp(V, 0).max())
    gid, names = G.groups(part, V, FT)
    dmax_g = {n: a.dmax for n in names}
    for kv in a.dmax_group:
        k, v = kv.split('=')
        dmax_g[k] = float(v)
    dmax_g = {k: v / 100 * L for k, v in dmax_g.items()}
    charts = Charts([(UG, T)], (2048, 2048), 2)
    if a.all is not None:
        ratios = {n: a.all for n in names} | ratios
    if a.start:
        st = np.load(a.start)
        T, gid = st['faces'].astype(int), st['group'].astype(int)
        FT = w[T]
        nf = len(T)

    T = T.copy()
    alive = np.ones(nf, bool)
    vf = [set() for _ in range(nt)]
    for f in range(nf):
        for x in FT[f]:
            vf[x].add(f)
    gw = [[] for _ in range(nt)]
    for g, t in enumerate(w):
        gw[t].append(g)

    # edges: count faces per topological edge
    from collections import defaultdict
    ef = defaultdict(list)
    for f in range(nf):
        a0, a1, a2 = FT[f]
        for e in ((a0, a1), (a1, a2), (a2, a0)):
            ef[(min(e), max(e))].append(f)
    locked = np.zeros(nt, bool)
    boundary = np.zeros(nt, bool)
    bedges = set()
    for e, fs in ef.items():
        if len(fs) > 2:
            locked[list(e)] = True
        elif len(fs) == 1:
            boundary[list(e)] = True
            bedges.add(e)
    # group of each vertex; borders and kept groups locked
    vgroup = np.full(nt, -1)
    for t in range(nt):
        gs = {int(gid[f]) for f in vf[t]}
        if len(gs) > 1:
            locked[t] = True
        vgroup[t] = gs.pop() if len(gs) == 1 else -1
        if vgroup[t] >= 0 and ratios.get(names[vgroup[t]], 1.0) >= 1.0:
            locked[t] = True
    # tips (spikes, teeth, horn and blade points) and the bounding extremes do not move
    angle = np.zeros(nt)
    for f in range(nf):
        p = V[FT[f]]
        for k in range(3):
            e1, e2 = p[(k + 1) % 3] - p[k], p[(k + 2) % 3] - p[k]
            c = e1 @ e2 / max(np.linalg.norm(e1) * np.linalg.norm(e2), 1e-20)
            angle[FT[f][k]] += np.degrees(np.arccos(np.clip(c, -1, 1)))
    present = np.array([len(vf[t]) > 0 for t in range(nt)])
    tips = present & ~boundary & (angle < a.tip_deg)
    locked |= tips
    if a.keep:
        kv = json.load(open(a.keep)).get(part, [])
        locked[kv] = True
        print(f'  floor-contact vertices kept {len(kv)}')
    for ax in range(3):
        idx = np.where(present)[0]
        locked[idx[V[idx, ax].argmin()]] = True
        locked[idx[V[idx, ax].argmax()]] = True
    print(f'  tips kept {int(tips.sum())}, locked {int(locked.sum())} of {int(present.sum())} vertices')
    # quadrics
    Q = np.zeros((nt, 4, 4))
    for f in range(nf):
        p = V[FT[f]]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        ar = np.linalg.norm(n)
        if ar < 1e-14:
            continue
        n /= ar
        q = plane_quadric(p[0], n, ar / 2)
        for x in FT[f]:
            Q[x] += q
    for (i, j) in bedges:
        f = ef[(i, j)][0]
        p = V[FT[f]]
        fn = np.cross(p[1] - p[0], p[2] - p[0])
        fn /= max(np.linalg.norm(fn), 1e-14)
        e = V[j] - V[i]
        le = np.linalg.norm(e)
        if le < 1e-12:
            continue
        bn = np.cross(e / le, fn)
        bn /= max(np.linalg.norm(bn), 1e-14)
        q = plane_quadric(V[i], bn, BW * le * le)
        Q[i] += q
        Q[j] += q

    removed = [[] for _ in range(nt)]    # source vertices collapsed into each vertex's fan
    faces_left = {gi: int((gid == gi).sum()) for gi in range(len(names))}
    target = {gi: int(round(faces_left[gi] * ratios.get(n, 1.0))) for gi, n in enumerate(names)}
    version = np.zeros(nt, int)
    heap = []

    def neighbours(t):
        s = set()
        for f in vf[t]:
            s.update(FT[f])
        s.discard(t)
        return s

    def push(u, v):
        if locked[u] or vgroup[u] < 0:
            return
        x = np.append(V[v], 1.0)
        c = float(x @ (Q[u] + Q[v]) @ x)
        heapq.heappush(heap, (c, u, v, version[u], version[v]))

    for (i, j) in ef:
        push(i, j)
        push(j, i)

    def tri_quality(p):
        a_ = np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))
        s = ((p[1] - p[0]) ** 2).sum() + ((p[2] - p[1]) ** 2).sum() + ((p[0] - p[2]) ** 2).sum()
        return 2 * np.sqrt(3) * a_ / max(s, 1e-20)

    def try_collapse(u, v):
        fu = vf[u]
        fuv = [f for f in fu if v in FT[f]]
        if not fuv:
            return None
        # boundary: u on a boundary only along a boundary edge
        if boundary[u] and (min(u, v), max(u, v)) not in bedges:
            return None
        # link condition
        opp = set()
        for f in fuv:
            opp.update(x for x in FT[f] if x not in (u, v))
        if neighbours(u) & neighbours(v) != opp:
            return None
        if len(fuv) > 2:
            return None
        # wedge map: every glTF vertex of u in use needs one partner of v sharing a face
        used = {T[f][k] for f in fu for k in range(3) if FT[f][k] == u}
        wmap = {}
        for gu in used:
            cand = {T[f][k] for f in fuv if gu in T[f] for k in range(3) if FT[f][k] == v}
            if len(cand) != 1:
                return None
            wmap[gu] = cand.pop()
        surv = [f for f in fu if f not in fuv]
        newT, newF = [], []
        for f in surv:
            old = V[FT[f]]
            nft = np.where(FT[f] == u, v, FT[f])
            nt_ = np.array([wmap.get(g, g) if FT[f][k] == u else g for k, g in enumerate(T[f])])
            new = V[nft]
            n0 = np.cross(old[1] - old[0], old[2] - old[0])
            n1 = np.cross(new[1] - new[0], new[2] - new[0])
            l0, l1 = np.linalg.norm(n0), np.linalg.norm(n1)
            if l1 < 1e-14 or (l0 > 1e-14 and (n0 @ n1) / (l0 * l1) < 0.3):
                return None
            if tri_quality(new) < min(0.15, tri_quality(old)):
                return None
            uo, un = UG[T[f]], UG[nt_]
            ao = (uo[1, 0] - uo[0, 0]) * (uo[2, 1] - uo[0, 1]) - (uo[1, 1] - uo[0, 1]) * (uo[2, 0] - uo[0, 0])
            an = (un[1, 0] - un[0, 0]) * (un[2, 1] - un[0, 1]) - (un[1, 1] - un[0, 1]) * (un[2, 0] - un[0, 0])
            if ao * an <= 0 or abs(an) < 1e-12:
                return None
            newT.append(nt_)
            newF.append(nft)
        if not newT:
            return None
        newT, newF = np.array(newT), np.array(newF)
        # chart guard
        bad = charts.test(UG, newT, 0.02)[0]
        if bad.any():
            return None
        # distance guard: removed source vertices onto the new fan, new fan samples onto the source
        dm = dmax_g[names[vgroup[u]]]
        fan = [f for f in vf[v] if f not in fuv] + []
        fanF = np.concatenate([np.array([FT[f] for f in fan], int).reshape(-1, 3), newF])
        pts = np.array([u] + removed[u] + removed[v])
        tri = V[fanF]
        best = np.full(len(pts), np.inf)
        for j in range(len(fanF)):
            q, _ = closest_on_triangles(V[pts], np.repeat(tri[j:j + 1, 0], len(pts), 0),
                                        np.repeat(tri[j:j + 1, 1], len(pts), 0), np.repeat(tri[j:j + 1, 2], len(pts), 0))
            best = np.minimum(best, np.linalg.norm(V[pts] - q, axis=1))
        if best.max() > dm:
            return None
        bary = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 1, 0], [0, 1, 1], [1, 0, 1]], float)
        bary /= bary.sum(1, keepdims=True)
        smp = np.einsum('sk,fkc->fsc', bary, V[newF]).reshape(-1, 3)
        d, _, _ = closest(smp, V, FT0, k=16)
        if d.max() > dm:
            return None
        return fuv, surv, newT, newF

    done = 0
    while heap:
        c, u, v, vu, vv = heapq.heappop(heap)
        if vu != version[u] or vv != version[v] or locked[u]:
            continue
        g = vgroup[u]
        if g < 0 or faces_left[g] <= target[g]:
            continue
        r = try_collapse(u, v)
        if r is None:
            continue
        fuv, surv, newT, newF = r
        for f in fuv:
            alive[f] = False
            for x in FT[f]:
                vf[x].discard(f)
            faces_left[int(gid[f])] -= 1
        for f, nt_, nft in zip(surv, newT, newF):
            T[f] = nt_
            FT[f] = nft
            vf[v].add(f)
        vf[u] = set()
        Q[v] += Q[u]
        removed[v] += [u] + removed[u]
        removed[u] = []
        if boundary[u]:
            bedges.discard((min(u, v), max(u, v)))
            for f in surv:
                pass
        # boundary edges incident to u move to v
        for e in [e for e in bedges if u in e]:
            bedges.discard(e)
            o = e[0] if e[1] == u else e[1]
            if o != v:
                bedges.add((min(o, v), max(o, v)))
        locked[u] = True
        version[u] += 1
        version[v] += 1
        done += 1
        for n_ in neighbours(v):
            version[n_] += 1
        for n_ in neighbours(v):
            push(v, n_)
            push(n_, v)
            for m_ in neighbours(n_):
                push(n_, m_)
    keep = np.where(alive)[0]
    out = T[keep]
    np.savez(W / f'{part}_{a.tag}_q.npz', faces=out, group=gid[keep])
    # errors
    used = np.unique(out)
    Fo = w[out]
    e_src, _, _ = closest(V, V, Fo)
    from meshdist import sample_surface
    pts, _ = sample_surface(V, FT0, n=30000)
    e_smp, _, _ = closest(pts, V, Fo)
    pts2, _ = sample_surface(V, Fo, n=30000)
    e_red, _, _ = closest(pts2, V, FT0)
    cb = charts.test(UG, out, 0.02)[0]
    rows = {'part': part, 'tag': a.tag, 'ratios': ratios, 'dmax_pct': a.dmax, 'dmax_group': a.dmax_group,
            'start': a.start, 'tip_deg': a.tip_deg, 'keep': a.keep,
            'source_faces': int(len(FT0)), 'start_faces': int(nf), 'faces': int(len(out)), 'longest_m': L, 'collapses': done,
            'src_vertex_max_pct': float(e_src.max() / L * 100), 'src_vertex_p99_pct': float(np.percentile(e_src, 99) / L * 100),
            'src_sample_max_pct': float(e_smp.max() / L * 100), 'src_sample_mean_pct': float(e_smp.mean() / L * 100),
            'red_sample_max_pct': float(e_red.max() / L * 100), 'chart_escapes': int(cb.sum()),
            'groups': {n: {'source': int((gid == gi).sum()), 'faces': int((gid[keep] == gi).sum()),
                           'target': target[gi], 'ratio': ratios.get(n, 1.0)} for gi, n in enumerate(names)}}
    json.dump(rows, open(W / f'{part}_{a.tag}_q.json', 'w'), indent=1)
    print(f"{part} {a.tag}: {nf} -> {len(out)}  src max {rows['src_vertex_max_pct']:.3f} % p99 "
          f"{rows['src_vertex_p99_pct']:.3f} %, samples max {rows['src_sample_max_pct']:.3f} % mean "
          f"{rows['src_sample_mean_pct']:.4f} %, reduced max {rows['red_sample_max_pct']:.3f} %, chart escapes "
          f"{rows['chart_escapes']}, unused vertices {len(PG) - len(used)}")
    for n, gr in rows['groups'].items():
        print(f"   {n:12s} {gr['source']:5d} -> {gr['faces']:5d} (target {gr['target']}, r {gr['ratio']})")


if __name__ == '__main__':
    main()
