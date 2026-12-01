#!/usr/bin/env python3
"""Ladder measurements of reduced capes (cape_mpqem.py steps) against the source cape, on every frame of every clip.

    cape_eval.py <source glb> <steps.npz> [tag ...] [--fps 30] [--json out.json]

Correspondence: the cape's UV is its (u, v) grid parameter, a bijection of the sheet onto [0, 1]^2, and every reduced
vertex is a source vertex. Each source vertex is located in the reduced triangulation in UV (outer sheet; the inner
sheet uses the same barycentrics on the twin faces; strip vertices are boundary points), so the reduced surface point
that stands for it is known exactly, in every pose.
Per step and clip:
  surf   distance from each source outer vertex to the reduced outer surface (shape change; p99 and max, mm);
  dev    distance between each source vertex and its reduced surface point (p99 and max, mm);
  inside remake_c's cloth_clearance.py test on those reduced surface points instead of the reduced vertices only (a
         cape point is inside the body when at least 6 of its 8 nearest body vertices within 6 cm face away from it;
         depth = their median distance behind), so a coarse face that cuts through an arm where the source sheet ran
         round it is counted. The source row is the original gate (its points are its vertices). Collar band (v < 0.1)
         apart, as in the original.
         `deepest` is the deepest point over every frame of the clip, whatever the frame's count.
  low    lowest cape point (the reduced mesh's own vertices: a triangle's lowest point is a corner)."""
import argparse
import json

import numpy as np
from scipy.spatial import cKDTree

import cape_lib as cl


def locate(uv_pts, uv, T):
    """triangle index and barycentrics of each 2D point in the triangulation (uv, T)"""
    a, b, c = uv[T[:, 0]], uv[T[:, 1]], uv[T[:, 2]]
    v0, v1 = b - a, c - a
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    tri = np.full(len(uv_pts), -1); bary = np.zeros((len(uv_pts), 3)); best = np.full(len(uv_pts), -9.0)
    for s in range(0, len(uv_pts), 256):
        p = uv_pts[s:s + 256, None, :] - a[None]
        l1 = (p[..., 0] * v1[:, 1] - v1[:, 0] * p[..., 1]) / den
        l2 = (v0[:, 0] * p[..., 1] - p[..., 0] * v0[:, 1]) / den
        l0 = 1 - l1 - l2
        m = np.minimum(np.minimum(l0, l1), l2)
        k = m.argmax(1)
        r = np.arange(len(k))
        tri[s:s + 256] = k; best[s:s + 256] = m[r, k]
        bary[s:s + 256] = np.stack([l0[r, k], l1[r, k], l2[r, k]], 1)
    assert best.min() > -1e-6, best.min()
    return tri, np.clip(bary, 0, 1) / np.clip(bary, 0, 1).sum(1, keepdims=True)


def point_tri_dist(p, a, b, c):
    """distance from points p (n,3) to triangles (n,k,3) a, b, c: (n,k)  (Ericson, Real-Time Collision Detection 5.1.5)"""
    p = p[:, None, :]
    ab, ac, ap_ = b - a, c - a, p - a
    d1 = (ab * ap_).sum(-1); d2 = (ac * ap_).sum(-1)
    bp = p - b; d3 = (ab * bp).sum(-1); d4 = (ac * bp).sum(-1)
    cp = p - c; d5 = (ab * cp).sum(-1); d6 = (ac * cp).sum(-1)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-30, 1e-30, va + vb + vc)
    v = vb / den; w = vc / den
    q = a + ab * v[..., None] + ac * w[..., None]
    with np.errstate(divide='ignore', invalid='ignore'):
        t_ab = np.clip(d1 / (d1 - d3), 0, 1); t_ac = np.clip(d2 / (d2 - d6), 0, 1)
        t_bc = np.clip((d4 - d3) / ((d4 - d3) + (d5 - d6)), 0, 1)
    e1 = a + ab * np.nan_to_num(t_ab)[..., None]
    e2 = a + ac * np.nan_to_num(t_ac)[..., None]
    e3 = b + (c - b) * np.nan_to_num(t_bc)[..., None]
    inside = (va >= 0) & (vb >= 0) & (vc >= 0)
    d_in = np.linalg.norm(p - q, axis=-1)
    d_e = np.minimum(np.minimum(np.linalg.norm(p - e1, axis=-1), np.linalg.norm(p - e2, axis=-1)),
                     np.linalg.norm(p - e3, axis=-1))
    return np.where(inside, d_in, d_e)


def surf_dist(pts, X, T, k=12):
    """distance from each point to the nearest of the k triangles with the nearest centroids"""
    cen = X[T].mean(1)
    _, idx = cKDTree(cen).query(pts, k=min(k, len(T)))
    tri = X[T[idx]]
    return point_tri_dist(pts, tri[..., 0, :], tri[..., 1, :], tri[..., 2, :]).min(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb')
    ap.add_argument('steps')
    ap.add_argument('tags', nargs='*')
    ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--json')
    ap.add_argument('--installed-lod', type=int, action='append', default=[],
                    help='also measure the source GLB\'s own cape of colour LOD N (its own grid and weights)')
    a = ap.parse_args()
    model = cl.load(a.glb)
    _, mi = cl.body_mesh(model)
    prims = model.doc['meshes'][mi]['primitives']
    ci = cl.cape_index(model, mi)
    P, N, UV, J, W, I = cl.prim_arrays(model, prims[ci])
    st = cl.structure(P, UV, J, W, I)
    ng, nf = st['ng'], st['nf']
    steps = np.load(a.steps)
    tags = a.tags or list(steps.keys())
    # every source cape vertex -> (outer grid vertex, layer): strips map to their boundary point
    grid = np.concatenate([np.arange(ng), np.arange(ng), np.zeros(len(P) - 2 * ng, int)])
    layer = np.concatenate([np.zeros(ng, int), np.ones(ng, int), np.zeros(len(P) - 2 * ng, int)])
    for s in st['strips']:
        k = np.arange(s['n'])
        grid[s['vbase'] + 2 * k] = s['outer']; grid[s['vbase'] + 2 * k + 1] = s['outer']
        layer[s['vbase'] + 2 * k + 1] = 1
    collar = UV[:, 1] < 0.1
    corr = {'src': None}
    for tag in tags:
        F = steps[tag]
        outer = F[(F < ng).all(1)]
        tri, bary = locate(UV[:ng], UV, outer)
        corners = outer[tri][grid] + layer[:, None] * ng          # (n, 3) source vertices of the standing-in face
        corr[tag] = (corners, bary[grid], np.unique(F), outer, None)
    for lod in a.installed_lod:
        lm = model.doc['meshes'][mi]['extras']['openyamm_lods'][lod - 1]
        lp = model.doc['meshes'][lm]['primitives']
        P1, _, UV1, J1, W1, I1 = cl.prim_arrays(model, lp[cl.cape_index(model, lm)])
        nu1 = int(round(1 / np.diff(np.unique(UV1[:, 0]))[0])) + 1
        nv1 = int(round(1 / np.diff(np.unique(UV1[:, 1]))[0])) + 1
        st1 = cl.structure(P1, UV1, J1, W1, I1, nu1, nv1)
        outer = I1[:st1['nf']]
        tri, bary = locate(UV[:ng], UV1, outer)
        corners = outer[tri][grid] + layer[:, None] * st1['ng']
        corr['installed_lod%d' % lod] = (corners, bary[grid], np.unique(I1), outer, (P1, J1, W1), len(I1))
    body = [cl.prim_arrays(model, p) for i, p in enumerate(prims) if i != ci]
    res = {k: {} for k in corr}
    for clip in model.clip_names():
        L = model.clip_length(clip)
        acc = {k: {'dev': [], 'surf': [], 'inside': (0.0, 0, 0.0), 'collar': 0.0, 'low': 9.0} for k in corr}
        for f in range(int(L * a.fps) + 1):
            t = min(f / a.fps, L)
            mats, _ = cl.joint_mats(model, clip, t)
            bp, bn = [], []
            for Pb, Nb, _, Jb, Wb, _ in body:
                m = np.einsum('vk,vkij->vij', Wb, mats[Jb])
                bp.append(np.einsum('vij,vj->vi', m[:, :3, :3], Pb) + m[:, :3, 3])
                n = np.einsum('vij,vj->vi', m[:, :3, :3], Nb)
                bn.append(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))
            bp, bn = np.concatenate(bp), np.concatenate(bn)
            tree = cKDTree(bp)
            cp = cl.skin(P, J, W, mats)
            for k, c in corr.items():
                if c is None:
                    pts = cp; low = cp[:, 1].min()
                else:
                    corners, bary, used, outerF, own = c[:5]
                    cq = cp if own is None else cl.skin(own[0], own[1], own[2], mats)
                    pts = np.einsum('vk,vkc->vc', bary, cq[corners])
                    low = cq[used, 1].min()
                    acc[k]['dev'].append(np.linalg.norm(pts - cp, axis=1))
                    acc[k]['surf'].append(surf_dist(cp[:ng], cq, outerF))
                d, i = tree.query(pts, k=8, distance_upper_bound=0.06)
                ok = np.isfinite(d)
                idx = np.where(ok, i, 0)
                behind = -np.einsum('vkj,vkj->vk', pts[:, None, :] - bp[idx], bn[idx])
                votes = np.where(ok, behind > 0, False).sum(1)
                depth = np.where(votes >= 6, np.median(np.where(ok, behind, 0), axis=1), 0.0)
                inside = depth > 0.005
                main = inside & ~collar
                w = acc[k]['inside']
                if main.any() and (int(main.sum()), depth[main].max()) > (w[1], w[2]):
                    acc[k]['inside'] = (t, int(main.sum()), float(depth[main].max()))
                if main.any():
                    acc[k]['deep'] = max(acc[k].get('deep', 0.0), float(depth[main].max()))
                if (inside & collar).any():
                    acc[k]['collar'] = max(acc[k]['collar'], float(depth[inside & collar].max()))
                acc[k]['low'] = min(acc[k]['low'], float(low))
        for k in corr:
            r = acc[k]
            dev = np.concatenate(r['dev']) * 1000 if r['dev'] else np.zeros(1)
            srf = np.concatenate(r['surf']) * 1000 if r['surf'] else np.zeros(1)
            res[k][clip] = {'surf_p99': float(np.percentile(srf, 99)), 'surf_max': float(srf.max()),'dev_p99': float(np.percentile(dev, 99)), 'dev_max': float(dev.max()),
                            'inside_t': r['inside'][0], 'inside_n': r['inside'][1], 'inside_m': r['inside'][2],
                            'collar_m': r['collar'], 'low_m': r['low'], 'deepest_m': r.get('deep', 0.0)}
    for k in corr:
        n = len(I) if k == 'src' else (corr[k][5] if len(corr[k]) > 5 else len(steps[k]))
        print('== %s  cape %d' % (k, n))
        for clip, r in res[k].items():
            print('  %-9s surf p99 %5.2f max %5.2f | dev p99 %5.2f max %5.2f mm | inside %.2fs %3d pts %.3f m, deepest %.3f m | collar %.3f | low %.3f' % (
                clip, r['surf_p99'], r['surf_max'], r['dev_p99'], r['dev_max'], r['inside_t'], r['inside_n'], r['inside_m'],
                r['deepest_m'], r['collar_m'], r['low_m']))
        print('  WORST surf p99 %.2f max %.2f mm' % (max(r['surf_p99'] for r in res[k].values()),
                                                      max(r['surf_max'] for r in res[k].values())))
        print('  WORST deepest inside over every frame %.3f m' % max(r['deepest_m'] for r in res[k].values()))
        print('  WORST dev p99 %.2f max %.2f mm, inside %.3f m, collar %.3f m, low %.3f m' % (
            max(r['dev_p99'] for r in res[k].values()), max(r['dev_max'] for r in res[k].values()),
            max(r['inside_m'] for r in res[k].values()), max(r['collar_m'] for r in res[k].values()),
            min(r['low_m'] for r in res[k].values())))
    if a.json:
        open(a.json, 'w').write(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
