"""Tier C of the winged priest wears Maestro's tall gold headdress (xm1018): a ribbed gold cylinder over the coif,
from the brow to 12 cm above the crown, a little wider at the top, with a rolled rim at the brow and a low domed top.
Built on every LOD (not the shadow meshes) with claude_shared/tier_prop.py: rigid on Head, painted from the gold collar's
ornament in each LOD's own atlas (the headdress's angle and height mapped onto the collar's front arc and its ornament
rows), shown for rob_c only. Audit fix F4 (2026-12-12), winged_priest REVIEW row 3.
Usage: headdress_c.py <in glb> <out glb> [report json]"""
import json
import sys
from pathlib import Path

import numpy as np

CS = Path(__file__).resolve().parents[2] / 'claude_shared'
sys.path.insert(0, str(CS))
from glb import Glb  # noqa: E402
import tier_prop  # noqa: E402
from reduction_uv_audit import Charts  # noqa: E402

BASE_Y = 1.545          # the foot, sunk into the coif's crown
TOP_Y = 1.650           # the wall's top
DOME = 0.035
GAP = 0.004             # clear of the coif
RADIUS = 0.060          # cap radius (0: follow the head)
FLARE = 1.06            # top radius / base radius: a little wider at the top, as Maestro's
RIB = 0.0025            # ribs: every other column stands out this much
RIM_H, RIM_OUT = 0.016, 0.005
COLLAR_ARC = np.radians(50)        # the collar's front arc the ornament is taken from
COLLAR_Y = (1.205, 1.262)          # its ornament rows (bottom, top)
SEGMENTS = {0: 32, 1: 32, 2: 20, 3: 12}
ROWS = {0: 8, 1: 8, 2: 5, 3: 3}
DOME_RINGS = {0: 5, 1: 5, 2: 3, 3: 2}


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def build(g, mi, head_joint, body_joints, centre, neck):
    doc = g.doc
    pr = doc['meshes'][mi]['primitives'][0]
    P = g.accessor(pr['attributes']['POSITION']).astype(float)
    T = g.accessor(pr['indices']).reshape(-1, 3)
    UV = g.accessor(pr['attributes']['TEXCOORD_0']).astype(float)
    J = g.accessor(pr['attributes']['JOINTS_0'])
    W = g.accessor(pr['attributes']['WEIGHTS_0'])
    dom = J[np.arange(len(J)), W.argmax(1)]
    HT = T[(dom == head_joint)[T].all(1)]
    CT = T[np.isin(dom, body_joints)[T].all(1)]

    def outer(Tset, cx, cz, theta, y, far=0.4):
        d = np.c_[np.sin(theta), np.zeros_like(theta), np.cos(theta)]
        o = np.c_[cx + d[:, 0] * far, y, cz + d[:, 2] * far]
        t, k, w = tier_prop.ray_surface(P, Tset, o, -d)
        r = far - t
        uv = (w[:, :, None] * UV[Tset[np.maximum(k, 0)]]).sum(1)
        src = Tset[np.maximum(k, 0)][np.arange(len(k)), w.argmax(1)]
        return r, uv, src, np.isnan(t)

    n, m = SEGMENTS[mi], ROWS[mi]
    th = np.linspace(-np.pi, np.pi, n, endpoint=False)
    rb, _, _, miss = outer(HT, centre[0], centre[2], th, np.full(n, BASE_Y))
    rb = np.where(miss, np.nanmedian(np.where(miss, np.nan, rb)), rb) + GAP
    if RADIUS:                                           # Maestro's cap is a round cylinder narrower than the head
        rb = np.full(n, RADIUS)
    rib = np.where(np.arange(n) % 2 == 0, RIB, 0.0)

    def collar_uv(theta, frac):
        """The collar's texel for headdress angle theta and height fraction frac (0 rim .. 1 top)."""
        th_ = np.abs((np.asarray(theta, float) + np.pi) % (2 * np.pi) - np.pi)   # mirrored: no seam at the back
        tc = th_ / np.pi * COLLAR_ARC
        y = COLLAR_Y[0] + (COLLAR_Y[1] - COLLAR_Y[0]) * np.asarray(frac, float)
        r, uv, src, miss_ = outer(CT, neck[0], neck[2], tc, np.broadcast_to(y, tc.shape).copy())
        if miss_.any():                                  # a ray past the collar: the front centre's texel
            r0, uv0, s0, _ = outer(CT, neck[0], neck[2], np.zeros(1), np.full(1, float(np.mean(COLLAR_Y))))
            uv[miss_], src[miss_] = uv0[0], s0[0]
        return uv, src

    verts, norms, uvs, srcs, tris = [], [], [], [], []

    def add(p, nrm, uv, src):
        verts.append(np.asarray(p, float))
        norms.append(np.asarray(nrm, float))
        uvs.append(uv)
        srcs.append(src)
        return len(verts) - 1

    def tri(a, b, c, want):
        pa, pb, pc = verts[a], verts[b], verts[c]
        tris.append((a, b, c) if np.cross(pb - pa, pc - pa) @ want >= 0 else (a, c, b))

    rad = np.c_[np.sin(th), np.zeros(n), np.cos(th)]
    c0 = np.array([centre[0], 0, centre[2]])
    up = np.array([0, 1.0, 0])
    hs = np.linspace(0, 1, m + 1)
    # wall: rows from the rim to the top, ribbed columns, flat-shaded quads (own vertices; ribs read as facets)
    for i in range(n):
        j = (i + 1) % n
        tj = th[j] if j else th[0] + 2 * np.pi
        for a in range(m):
            f0, f1 = hs[a], hs[a + 1]
            pts = []
            for (k, tt) in ((i, th[i]), (j, tj)):
                for f in (f0, f1):
                    r = rb[k] * (1 + (FLARE - 1) * f) + rib[k]
                    pts.append((c0 + rad[k] * r + up * (BASE_Y + RIM_H + (TOP_Y - BASE_Y - RIM_H) * f), tt, f))
            (p00, t0, _), (p01, _, _), (p10, t1, _), (p11, _, _) = pts
            nrm = unit(np.cross(p10 - p00, p01 - p00))
            outw = unit((p00 + p11) / 2 - (c0 + up * p00[1]))
            if nrm @ outw < 0:
                nrm = -nrm
            uvq, sq = collar_uv(np.array([t0, t1, t0, t1]), np.array([f0, f0, f1, f1]))
            if np.linalg.norm(uvq[1] - uvq[0]) > 0.05:      # across the back seam: keep the near side's texels
                uvq[1], uvq[3] = uvq[0], uvq[2]
            ri, rj = rad[i], rad[j]                       # smooth shading round the wall (the ribs are in the paint)
            ia, ib = add(p00, ri, uvq[0], sq[0]), add(p10, rj, uvq[1], sq[1])
            ic, id_ = add(p01, ri, uvq[2], sq[2]), add(p11, rj, uvq[3], sq[3])
            tri(ia, ib, id_, nrm)
            tri(ia, id_, ic, nrm)
    # rim at the brow: a short outward band
    for i in range(n):
        j = (i + 1) % n
        tj = th[j] if j else th[0] + 2 * np.pi
        ring = []
        for (k, tt) in ((i, th[i]), (j, tj)):
            r = rb[k] + RIM_OUT
            ring.append((c0 + rad[k] * r + up * (BASE_Y - 0.002), c0 + rad[k] * r + up * (BASE_Y + RIM_H), tt))
            ring.append((c0 + rad[k] * (rb[k] - 0.001) + up * (BASE_Y - 0.002), None, tt))
        (a0, a1, t0), (b0_, _, _), (c0_, c1, t1), (d0, _, _) = ring
        uvq, sq = collar_uv(np.array([t0, t1, t0, t1]), np.array([0.5, 0.5, 0.62, 0.62]))
        if np.linalg.norm(uvq[1] - uvq[0]) > 0.05:
            uvq[1], uvq[3] = uvq[0], uvq[2]
        nrm = unit(np.r_[rad[i][0], 0, rad[i][2]])
        ia, ib, ic, id_ = add(a0, nrm, uvq[0], sq[0]), add(c0_, nrm, uvq[1], sq[1]), add(a1, nrm, uvq[2], sq[2]), \
            add(c1, nrm, uvq[3], sq[3])
        tri(ia, ib, id_, nrm)
        tri(ia, id_, ic, nrm)
        # the rim's underside, back to the wall's foot
        dn = -up
        ie, iff = add(b0_, dn, uvq[0], sq[0]), add(d0, dn, uvq[1], sq[1])
        ia2, ib2 = add(a0, dn, uvq[0], sq[0]), add(c0_, dn, uvq[1], sq[1])
        tri(ie, iff, ib2, dn)
        tri(ie, ib2, ia2, dn)
        # the rim's top, onto the wall
        ia3, ib3 = add(a1, up, uvq[2], sq[2]), add(c1, up, uvq[3], sq[3])
        w0 = c0 + rad[i] * (rb[i] + rib[i]) + up * (BASE_Y + RIM_H)
        w1 = c0 + rad[j] * (rb[j] + rib[j]) + up * (BASE_Y + RIM_H)
        iw0, iw1 = add(w0, up, uvq[2], sq[2]), add(w1, up, uvq[3], sq[3])
        tri(iw0, iw1, ib3, up)
        tri(iw0, ib3, ia3, up)
    # domed top: rings of a quarter ellipse to the centre (smooth normals)
    steps = DOME_RINGS[mi]
    ang = np.linspace(0, np.pi / 2, steps + 1)
    for s_ in range(steps):
        a0, a1 = ang[s_], ang[s_ + 1]
        for i in range(n):
            j = (i + 1) % n
            tj = th[j] if j else th[0] + 2 * np.pi
            ring = []
            for a in (a0, a1):
                for k in (i, j):
                    r = (rb[k] * FLARE + rib[k]) * np.cos(a)
                    p = c0 + rad[k] * r + up * (TOP_Y + DOME * np.sin(a))
                    nn = unit(rad[k] * np.cos(a) / max(rb[k] * FLARE, 1e-6) + up * np.sin(a) / DOME)
                    ring.append((p, nn))
            uvq, sq = collar_uv(np.array([th[i], tj, th[i], tj]), np.array([0.45 - 0.1 * a0, 0.45 - 0.1 * a0,
                                                                              0.45 - 0.1 * a1, 0.45 - 0.1 * a1]))
            ids = [add(p, nn, uvq[q], sq[q]) for q, (p, nn) in enumerate(ring)]
            want = ring[0][1]
            if s_ == steps - 1:
                tri(ids[0], ids[1], ids[3], want)
            else:
                tri(ids[0], ids[1], ids[3], want)
                tri(ids[0], ids[3], ids[2], want)
    # Close the underside. The low edge is seated in the coif.
    uv0, s0 = collar_uv(np.array([0.0]), np.array([0.5]))
    cap = add(c0 + up * (BASE_Y - .002), -up, uv0[0], s0[0])
    ring = [add(c0 + rad[k] * (rb[k] - .001) + up * (BASE_Y - .002), -up, uv0[0], s0[0])
            for k in range(n)]
    for i in range(n):
        tri(cap, ring[i], ring[(i + 1) % n], -up)
    return (np.array(verts), unit(np.array(norms)), np.array(uvs), np.array(tris), np.array(srcs),
            {'segments': n, 'rows': m, 'triangles': len(tris),
             'base_radius_m': [round(float(rb.min()), 3), round(float(rb.max()), 3)]})


def fit_far_uv(g, mesh, vertices, normals, uv, faces, src):
    """Keep the collar motif inside its own far atlas charts.

    A cap facet can span two islands where a reduced collar has a seam.
    Split the UVs of just those faces, pulling each triangle toward the
    corner that keeps the largest continuous part of the motif.
    """
    prim = mesh['primitives'][0]
    cloth = g.accessor(prim['attributes']['TEXCOORD_0'])
    triangles = g.accessor(prim['indices']).reshape(-1, 3)
    material = g.doc['materials'][prim['material']]
    tex = material['pbrMetallicRoughness']['baseColorTexture']['index']
    size = g.image(g.doc['textures'][tex]['source']).size
    charts = Charts([(cloth, triangles)], size, 1)
    bad = np.flatnonzero(charts.test(uv, faces, .01)[0])
    corners = uv[faces[bad]]
    scales = np.array([.95, .85, .75, .6, .45, .3, .2, .1, .05, .02])
    for scale in scales:
        if not len(bad):
            break
        # Try all three anchors, preferring the smallest UV change.
        delta = (corners[:, :, None] - corners[:, None, :]) * (1 - scale)
        candidates = corners[:, None, :] + delta
        trials = candidates.reshape(-1, 2)
        index = np.arange(len(trials)).reshape(-1, 3)
        fails = charts.test(trials, index, .01)[0].reshape(len(bad), 3)
        best = np.where(fails, np.inf, np.sum(delta ** 2, axis=(2, 3))).argmin(1)
        ok = ~fails.all(1)
        take = faces[bad[ok]].ravel()
        start = len(uv)
        vertices = np.vstack([vertices, vertices[take]])
        normals = np.vstack([normals, normals[take]])
        uv = np.vstack([uv, candidates[ok, best[ok]].reshape(-1, 2)])
        src = np.r_[src, src[take]]
        faces[bad[ok]] = np.arange(start, len(uv)).reshape(-1, 3)
        bad, corners = bad[~ok], corners[~ok]
    assert not len(bad), bad
    unique, remap = np.unique(faces, return_inverse=True)
    return vertices[unique], normals[unique], uv[unique], remap.reshape(-1, 3), src[unique]


def main():
    g = Glb(sys.argv[1])
    doc = g.doc
    skin = doc['skins'][0]
    names = [doc['nodes'][j].get('name', '') for j in skin['joints']]
    hj = names.index('Head')
    body_joints = [k for k, nm in enumerate(names) if any(s in nm for s in ('Spine', 'Neck', 'Clavicle', 'Chest'))]
    vnames = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
    vc = vnames.index('rob_c')
    pr0 = doc['meshes'][0]['primitives'][0]
    P0 = g.accessor(pr0['attributes']['POSITION'])
    J0 = g.accessor(pr0['attributes']['JOINTS_0'])
    W0 = g.accessor(pr0['attributes']['WEIGHTS_0'])
    hv = J0[np.arange(len(J0)), W0.argmax(1)] == hj
    ring = hv & (np.abs(P0[:, 1] - BASE_Y) < 0.015)
    centre = np.array([(P0[ring][:, 0].min() + P0[ring][:, 0].max()) / 2, BASE_Y,
                       (P0[ring][:, 2].min() + P0[ring][:, 2].max()) / 2])
    nv = np.isin(J0[np.arange(len(J0)), W0.argmax(1)], body_joints) & (np.abs(P0[:, 1] - 1.26) < 0.03)
    neck = np.array([(P0[nv][:, 0].min() + P0[nv][:, 0].max()) / 2, 1.26, (P0[nv][:, 2].min() + P0[nv][:, 2].max()) / 2])
    rep = {'centre': np.round(centre, 4).tolist(), 'neck': np.round(neck, 4).tolist(), 'meshes': {}}
    cache = {}
    for mi, mesh in enumerate(doc['meshes']):
        if 'Shadow' in mesh.get('name', ''):
            continue
        mapping = doc['meshes'][mi]['primitives'][0]['extensions']['KHR_materials_variants']['mappings']
        shown = {vc: next(mp['material'] for mp in mapping if vc in mp['variants'])}
        V, N, UV, T, S, info = build(g, mi, hj, body_joints, centre, neck)
        if mi >= 2:
            V, N, UV, T, S = fit_far_uv(g, mesh, V, N, UV, T, S)
        tier_prop.append_part(g, mi, 0, V, N, UV, T, S, hj, shown, cache)
        rep['meshes'][mesh['name']] = info
    g.save(sys.argv[2])
    print('HEADDRESS', json.dumps(rep))
    if len(sys.argv) > 3:
        json.dump(rep, open(sys.argv[3], 'w'), indent=1)


if __name__ == '__main__':
    main()
