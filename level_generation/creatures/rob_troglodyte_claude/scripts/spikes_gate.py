#!/usr/bin/env python3
"""Spike gate (coordinator 2026-12-11: "Check that no spike enters the body or an arm in any clip ... plus a spike-to-body
test like the blade gate, on every LOD and shadow mesh"). For every mesh of the body (LOD0-3 and the four shadow
meshes) and every clip at 48 fps, with the spike primitives found by their materials (Spike_B / Spike_C on a variant):
- spike in body: each spike's exposed edges (both ends at uv v >= 0.19: the collar's top ring and the horn; the
  collar's sides cross the skin by design) crossing the body's faces outside that spike's own collar zone (bind space:
  within the collar's radius + --root of the collar's axis); depth = the inner end's distance behind the crossed face,
  at most half the chord for an edge that goes in and out again (cm). A crossing test, not a nearest-face sign: the
  open-mouth head has its palate a few cm under its top, facing down;
- body in spike: body edges (both ends outside that spike's collar zone) crossing the spike's horn or the collar's top,
  depth as above.
  Spikes are numbered head first, as in spikes.json;
- spike on spike: a spike's exposed edges through another spike of the same tier (a fault), or a head spike's (Bip01
  Head >= 0.7) through a spike of the other tier that is an obstacle to the shared gates' head_penetration_mm (head +
  neck weight < 0.2): the tiers are never shown together, but those gates see both (reported, not failed);
- the floor: the lowest spike point (cm; y = 0 is the floor);
- with --prop: the held spear (LOD0, at the socket node "Spear") against the spikes: points of the shaft's axis every
  1 cm closer to a spike surface than the shaft's radius (or inside), depth (cm).
Reports the worst per clip and mesh; exit 1 when any depth exceeds --limit (cm) outside --skip clips.
Usage: spikes_gate.py <glb> [--prop props/rob_troglodyte_spear.glb] [--json out] [--meshes 0,1,...] [--clips ...]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared'))
from glb_pose import Glb, Model  # noqa: E402
from detached_parts_audit import closest_on_triangles  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('--prop', default='')
ap.add_argument('--json', default='')
ap.add_argument('--meshes', default='')
ap.add_argument('--clips', default='')
ap.add_argument('--fps', type=float, default=48.0)
ap.add_argument('--root', type=float, default=0.015)
ap.add_argument('--limit', type=float, default=0.5)
ap.add_argument('--shaft-radius', type=float, default=0.028)
o = ap.parse_args()

g = Glb(Path(o.glb))
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
mats = [mt['name'] for mt in doc['materials']]
body_node = next(i for i, n in enumerate(doc['nodes']) if 'mesh' in n and 'skin' in n)
bm = doc['nodes'][body_node]['mesh']
mesh_ids = [bm] + doc['meshes'][bm]['extras']['openyamm_lods'] + doc['meshes'][bm]['extras']['openyamm_shadow_lods']
if o.meshes:
    mesh_ids = [mesh_ids[int(k)] for k in o.meshes.split(',')]


def is_spike(pr):
    maps = pr.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
    return any(mats[mp['material']].startswith('Spike_') and mats[mp['material']] != 'Spike_Hidden' for mp in maps)


def load(pr):
    at = pr['attributes']
    P = g.accessor(at['POSITION']).astype(np.float64)
    T = g.accessor(pr['indices']).astype(np.int64).reshape(-1, 3)
    Jn = g.accessor(at['JOINTS_0']).astype(np.int64)
    W = g.accessor(at['WEIGHTS_0']).astype(np.float64)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-12)
    UV = g.accessor(at['TEXCOORD_0']) if 'TEXCOORD_0' in at else None
    return P, T, Jn, W, UV


def skin(P, Jn, W, palette):
    blended = np.einsum('vk,vkij->vij', W, palette[Jn])
    return np.einsum('vij,vj->vi', blended, np.c_[P, np.ones(len(P))])[:, :3]


def components(P, T):
    key = np.round(P / 1e-6).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    n = weld.max() + 1
    a = np.r_[weld[T[:, 0]], weld[T[:, 1]], weld[T[:, 2]]]
    b = np.r_[weld[T[:, 1]], weld[T[:, 2]], weld[T[:, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    return lab[weld]


def signed(pts, X, tris, k=24):
    """signed distance of pts to the surface (X, tris): - behind the nearest face (by its normal) within 6 cm, m"""
    a, b, c = X[tris[:, 0]], X[tris[:, 1]], X[tris[:, 2]]
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    k = min(k, len(tris))
    _, near = cKDTree((a + b + c) / 3).query(pts, k=k)
    near = near.reshape(len(pts), -1)
    rep = np.repeat(pts, near.shape[1], 0)
    q, _ = closest_on_triangles(rep, a[near.ravel()], b[near.ravel()], c[near.ravel()])
    d = np.linalg.norm(rep - q, axis=1).reshape(near.shape)
    best = d.argmin(1)
    rows = np.arange(len(pts))
    qb = q.reshape(*near.shape, 3)[rows, best]
    side = np.einsum('ij,ij->i', pts - qb, n[near[rows, best]])
    # behind the nearest face and within 6 cm of it (as arm_hand_gate.py: a point far from every face is not 'inside')
    return np.where((side < 0) & (d[rows, best] <= 0.06), -d[rows, best], np.maximum(d[rows, best], 1e-9))


def edges(T):
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    return np.unique(e, axis=0)


def seg_dist(Q, a, b):
    ab = b - a
    t = np.clip((Q - a) @ ab / max(float(ab @ ab), 1e-12), 0, 1)
    return np.linalg.norm(Q - (a + t[:, None] * ab), axis=1)


def crossings(A, B, X, tris, tree=None, allowed=None):
    """per segment A-B: the depth (m) of its inner end behind a face of (X, tris) that it crosses, 0 when none;
    tree: a prebuilt KD tree of the faces' centroids with its largest centroid-to-corner radius, (tree, rmax);
    allowed: a mask of the faces to test"""
    out = np.zeros(len(A))
    tri_of = np.full(len(A), -1)
    if not len(A) or not len(tris):
        return out, tri_of
    a, b, c = X[tris[:, 0]], X[tris[:, 1]], X[tris[:, 2]]
    if tree is None:
        cen = (a + b + c) / 3
        tree = (cKDTree(cen), float(np.max(np.linalg.norm(np.stack([a, b, c]) - cen, axis=2))))
    mid = (A + B) / 2
    half = np.linalg.norm(B - A, axis=1) / 2
    lists = tree[0].query_ball_point(mid, float(half.max()) + tree[1])
    si = np.repeat(np.arange(len(A)), [len(x) for x in lists])
    if not len(si):
        return out, tri_of
    ti = np.concatenate([np.asarray(x, int) for x in lists])
    if allowed is not None:
        keep = allowed[ti]
        si, ti = si[keep], ti[keep]
        if not len(si):
            return out, tri_of
    d = B[si] - A[si]
    e1 = b[ti] - a[ti]
    e2 = c[ti] - a[ti]
    h = np.cross(d, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = np.abs(det) > 1e-14
    f = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    sv = A[si] - a[ti]
    u = f * np.einsum('ij,ij->i', sv, h)
    q = np.cross(sv, e1)
    v = f * np.einsum('ij,ij->i', d, q)
    t = f * np.einsum('ij,ij->i', e2, q)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1)
    n = np.cross(e1, e2)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    da = np.einsum('ij,ij->i', A[si] - a[ti], n)
    db = np.einsum('ij,ij->i', B[si] - a[ti], n)
    depth = np.maximum(-np.minimum(da, db), 0.0)
    # an edge through the whole surface part (in and out again): at most half its chord between the two crossings
    L = np.linalg.norm(d, axis=1)
    hs, ht = si[hit], t[hit]
    o_ = np.lexsort((ht, hs))
    hs, ht = hs[o_], ht[o_]
    chord = np.full(len(A), np.inf)
    two = np.flatnonzero(hs[1:] == hs[:-1])
    if len(two):
        np.minimum.at(chord, hs[two], (ht[two + 1] - ht[two]) * L[hs[two]] / 2)
    depth = np.minimum(depth, chord[si])
    np.maximum.at(out, si[hit], depth[hit])
    for a_, t_, d_ in zip(si[hit], ti[hit], depth[hit]):
        if d_ >= out[a_]:
            tri_of[a_] = t_
    return out, tri_of


prop_axis = None
if o.prop:
    pm = Model(Glb(Path(o.prop)))
    prop = np.concatenate([p for p, _ in pm.skinned_positions(pm.world({}))])
    AX = int(np.argmax(prop.max(0) - prop.min(0)))
    mid = (prop.max(0) + prop.min(0)) / 2
    s = np.arange(prop[:, AX].min(), prop[:, AX].max(), 0.01)
    prop_axis = np.repeat(mid[None], len(s), 0)
    prop_axis[:, AX] = s
    prop_axis = np.c_[prop_axis, np.ones(len(prop_axis))]
    sock = names.index('Spear')

clips = [c for c in m.clips if not o.clips or c in o.clips.split(',')]
report = {}
fail = False
for mi in mesh_ids:
    mesh = doc['meshes'][mi]
    body = [load(pr) for pr in mesh['primitives'] if not is_spike(pr)]
    spikes = [load(pr) for pr in mesh['primitives'] if is_spike(pr)]
    tier_of = [mats[[mp for mp in pr['extensions']['KHR_materials_variants']['mappings']
                     if mats[mp['material']] != 'Spike_Hidden'][0]['material']]
               for pr in mesh['primitives'] if is_spike(pr)]
    # body as one surface
    BP, BT, BJ, BW, off = [], [], [], [], 0
    for P, T, Jn, W, _ in body:
        BP.append(P); BT.append(T + off); BJ.append(Jn); BW.append(W); off += len(P)
    BP, BT, BJ, BW = map(np.concatenate, (BP, BT, BJ, BW))
    sp_info = []
    head1, obstacle1 = {}, {}
    BE_all = edges(BT)
    for (P, T, Jn, W, UV), tier in zip(spikes, tier_of):
        lab = components(P, T)
        # a spike = the collar and horn parts that share a root; group by the collar's bottom centre (v == 0)
        parts = {}
        for c in np.unique(lab):
            v = lab == c
            bottom = v & (UV[:, 1] < 1e-4)
            parts[c] = P[bottom].mean(0) if bottom.any() else None
        collars = [c for c, r in parts.items() if r is not None]
        # numbered head first, as spikes.json: by the root's z in the Standing pose
        pal0 = m.world(m.sample('Standing', 0.0))[m.joints] @ m.inverse_binds
        zc = [skin(P[(lab == c) & (UV[:, 1] < 1e-4)], Jn[(lab == c) & (UV[:, 1] < 1e-4)],
                   W[(lab == c) & (UV[:, 1] < 1e-4)], pal0).mean(0)[2] for c in collars]
        collars = [collars[i] for i in np.argsort(-np.array(zc))]
        roots = np.array([parts[c] for c in collars])
        # each horn joins the collar whose top ring centre is nearest to the horn's base ring centre
        tops = np.array([P[(lab == c) & (UV[:, 1] > UV[lab == c, 1].max() - 1e-4)].mean(0) for c in collars])
        spike_of = np.zeros(len(P), int)
        for c in np.unique(lab):
            v = lab == c
            if parts[c] is not None:
                spike_of[v] = collars.index(c)
            else:
                hb = P[v & (UV[:, 1] < UV[v, 1].min() + 1e-4)].mean(0)
                spike_of[v] = int(np.argmin(np.linalg.norm(tops - hb, axis=1)))
        # exposed: the collar's top ring and the horn (the collar's sides cross the skin by design)
        exposed = UV[:, 1] >= 0.19
        E = edges(T)
        E = E[exposed[E[:, 0]] & exposed[E[:, 1]]]
        per = []
        for k, (r, tp) in enumerate(zip(roots, tops)):
            vk = np.flatnonzero(spike_of == k)
            # the surface the body must not enter: the horn and the collar's top (the collar's sides cross the skin
            # by design, and a coarse LOD's long skin edges run through them where the collar comes out)
            Tk = T[np.isin(T[:, 0], vk) & (UV[T, 1].min(1) >= 0.19)]
            Ek = E[spike_of[E[:, 0]] == k]
            # this spike's collar zone (bind space): within the collar's radius + --root of its axis segment
            ck = np.flatnonzero(lab == collars[k])
            rc_k = float(seg_dist(P[ck], r, tp).max())
            bc = (BP[BT[:, 0]] + BP[BT[:, 1]] + BP[BT[:, 2]]) / 3
            far_t = seg_dist(bc, r, tp) > rc_k + o.root
            bv_far = seg_dist(BP, r, tp) > rc_k + o.root
            BEk = BE_all[bv_far[BE_all[:, 0]] & bv_far[BE_all[:, 1]]]
            per.append((vk, Tk, Ek, far_t, BEk, T[np.isin(T[:, 0], vk)]))
        sp_info.append((P, T, Jn, W, per, tier))
        # head spikes (Bip01 Head >= 0.7, as the shared gates' head samples) and their obstacles (head + neck < 0.2)
        hjoint = m.joints.index(names.index('Bip01 Head'))
        njoint = m.joints.index(names.index('Bip02 Neck'))
        hw = [float((W[pk[0][0]] * (Jn[pk[0][0]] == hjoint)).sum()) for pk in per]
        nw = [float((W[pk[0][0]] * (Jn[pk[0][0]] == njoint)).sum()) for pk in per]
        head1[tier] = [h >= 0.7 for h in hw]
        obstacle1[tier] = [h + n < 0.2 for h, n in zip(hw, nw)]
    rep = {}
    for clip in clips:
        dur = max(m.clip_times(clip))
        worst = {'spike_in_body': 0.0, 'body_in_spike': 0.0, 'spear': 0.0, 'spike_on_spike': 0.0,
                 'cross_tier': 0.0}
        where = {}
        low = 9.0
        for t in np.arange(0, dur + 1e-9, 1 / o.fps):
            w = m.world(m.sample(clip, t))
            palette = w[m.joints] @ m.inverse_binds
            X = skin(BP, BJ, BW, palette)
            ba, bb, bcn = X[BT[:, 0]], X[BT[:, 1]], X[BT[:, 2]]
            cen = (ba + bb + bcn) / 3
            btree = (cKDTree(cen), float(np.max(np.linalg.norm(np.stack([ba, bb, bcn]) - cen, axis=2))))
            posed = []
            for P, T, Jn, W, per, tier in sp_info:
                S = skin(P, Jn, W, palette)
                low = min(low, float(S[:, 1].min()))
                posed.append((S, per, tier))
                for k, (vk, Tk, Ek, far_t, BEk, _) in enumerate(per):
                    if len(Ek):
                        dep_e, _ = crossings(S[Ek[:, 0]], S[Ek[:, 1]], X, BT, btree, far_t)
                        dep = float(dep_e.max())
                        if dep > worst['spike_in_body']:
                            worst['spike_in_body'] = dep
                            where['spike_in_body'] = f'{tier} spike {k + 1} at {t:.3f} s'
                    # body edges near the spike (prefilter 30 cm)
                    nearv = cKDTree(S[vk]).query(X, distance_upper_bound=0.3)[0] < 0.3
                    cand = BEk[nearv[BEk[:, 0]] | nearv[BEk[:, 1]]]
                    if len(cand):
                        dep_b, _ = crossings(X[cand[:, 0]], X[cand[:, 1]], S, Tk)
                        dep2 = float(dep_b.max())
                        if dep2 > worst['body_in_spike']:
                            worst['body_in_spike'] = dep2
                            vv = cand[dep_b.argmax(), 0]
                            jj = BJ[vv][np.argmax(BW[vv])]
                            where['body_in_spike'] = f'{tier} spike {k + 1} by {names[m.joints[jj]]} at {t:.3f} s'
                if prop_axis is not None:
                    A = (prop_axis @ w[sock].T)[:, :3]
                    near = cKDTree(S).query(A, distance_upper_bound=0.25)[0] < 0.25
                    if near.any():
                        sd3 = signed(A[near], S, T)
                        dep3 = float(max(0.0, (o.shaft_radius - sd3).max()))
                        if dep3 > worst['spear']:
                            worst['spear'] = dep3
                            where['spear'] = f'{tier} at {t:.3f} s'
            # spikes against each other: one's horn or collar top (exposed edges) through another's surface; the same
            # tier is a fault; across tiers (never shown together) it is information, but the shared gates see it
            for S1, per1, tier1 in posed:
                for k, (vk, _, Ek, _, _, _) in enumerate(per1):
                    c1 = S1[vk].mean(0)
                    r1 = float(np.linalg.norm(S1[vk] - c1, axis=1).max())
                    for S2, per2, tier2 in posed:
                        for l, (vl, _, _, _, _, Tl) in enumerate(per2):
                            if tier1 == tier2 and k == l:
                                continue
                            c2 = S2[vl].mean(0)
                            if np.linalg.norm(c1 - c2) > r1 + float(np.linalg.norm(S2[vl] - c2, axis=1).max()):
                                continue
                            d, _ = crossings(S1[Ek[:, 0]], S1[Ek[:, 1]], S2, Tl)
                            if tier1 != tier2 and not (head1[tier1][k] and obstacle1[tier2][l]):
                                continue          # across tiers only as the shared gates see it: head spikes
                            key = 'spike_on_spike' if tier1 == tier2 else 'cross_tier'
                            if d.max() > worst[key]:
                                worst[key] = float(d.max())
                                where[key] = f'{tier1} spike {k + 1} into {tier2} spike {l + 1} at {t:.3f} s'
        rep[clip] = {k: round(100 * v, 2) for k, v in worst.items()}
        rep[clip]['lowest_cm'] = round(100 * low, 2)
        rep[clip]['where'] = where
        bad = max(rep[clip]['spike_in_body'], rep[clip]['body_in_spike'], rep[clip]['spear'],
                  rep[clip]['spike_on_spike']) > o.limit
        fail |= bad
        print(f"{mesh['name']:24s} {clip:13s} spike in body {rep[clip]['spike_in_body']:5.2f} | body in spike "
              f"{rep[clip]['body_in_spike']:5.2f} | spike on spike {rep[clip]['spike_on_spike']:5.2f} (across tiers "
              f"{rep[clip]['cross_tier']:5.2f}) | spear {rep[clip]['spear']:5.2f} | lowest {rep[clip]['lowest_cm']:6.2f} cm"
              f" {'FAIL ' if bad else ''}{where}", flush=True)
    report[mesh['name']] = rep
if o.json:
    Path(o.json).write_text(json.dumps(report, indent=1))
print('SPIKES_GATE', 'FAIL' if fail else 'PASS')
sys.exit(1 if fail else 0)
