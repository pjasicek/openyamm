"""T2R goatee split, cap v2 (2026-12-12, after the first review of chin_A_vs_BC_v1.png): edit_level() for
t2r_goatee_split.py. The cap is no longer the goatee's own triangles squeezed inwards (a polygonal plate with a crease
under the lip) but a fresh, even disc mesh:

- the goatee disc (welded) is laid flat by a Tutte embedding (cut line on the unit circle by arc length);
- a hexagonal lattice of interior points fills the circle (count from --cap-tris per LOD), triangulated (Delaunay)
  with the cut-line vertices, which stay the head's own (no new vertex on the cut line, so no T-junction);
- the inner vertices are placed by a smooth fill: least squares on the Laplacian of the whole welded head surface
  (the head fixed), edge weights 1/length re-estimated three times, so the cap continues the jaw and lip smoothly;
- inside rule: every cap vertex >= --margin and every face sample >= --face-margin behind the goatee (its cut line
  lifted --lift), enforced as soft targets in the same least squares (the cap stays smooth where it is held back);
  where the goatee is too thin for that the goatee itself may be inflated, at most --max-inflate (recorded);
- skinning: each cap vertex takes the goatee's weights at the same point of the flat disc (barycentric blend of the
  goatee vertices' weights), then --weight-smooth passes of Laplacian smoothing over the cap with the cut line fixed;
- normals of the cap and of the cut-line positions (every vertex there) from the head and cap faces;
- UVs (placeholders): the goatee's at the same disc point.
"""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import Delaunay

import t2r_goatee_split as S


def boundary_loop(gw):
    e = np.concatenate([gw[:, [0, 1]], gw[:, [1, 2]], gw[:, [2, 0]]])
    key = np.sort(e, 1)
    u, cnt = np.unique(key, axis=0, return_counts=True)
    single = {tuple(k) for k in u[cnt == 1]}
    nxt = {}
    for a, b in e:                      # directed edges in face orientation
        if tuple(sorted((a, b))) in single:
            nxt[int(a)] = int(b)
    start = next(iter(nxt))
    loop = [start]
    while nxt[loop[-1]] != start:
        loop.append(nxt[loop[-1]])
    assert len(loop) == len(nxt), 'goatee boundary is not one loop'
    return loop


def laplacian(n, edges, wpos=None):
    a, b = edges[:, 0], edges[:, 1]
    if wpos is None:
        wgt = np.ones(len(a))
    else:
        wgt = 1.0 / np.maximum(np.linalg.norm(wpos[a] - wpos[b], axis=1), 1e-5)
    A = sparse.coo_matrix((np.r_[wgt, wgt], (np.r_[a, b], np.r_[b, a])), shape=(n, n)).tocsr()
    deg = np.asarray(A.sum(1)).ravel()
    return (sparse.identity(n) - sparse.diags(1.0 / np.maximum(deg, 1e-12)) @ A).tocsr()


def unique_edges(faces):
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    return np.unique(np.sort(e, 1), axis=0)


def tutte(gw, loop, wpos):
    ids = np.unique(gw)
    loc = {int(v): i for i, v in enumerate(ids)}
    lf = np.vectorize(loc.get)(gw)
    n = len(ids)
    L = laplacian(n, unique_edges(lf))
    seg = np.linalg.norm(wpos[loop] - wpos[np.roll(loop, -1)], axis=1)
    ang = np.r_[0, np.cumsum(seg)[:-1]] / seg.sum() * 2 * np.pi
    uv = np.zeros((n, 2))
    bidx = np.array([loc[v] for v in loop])
    uv[bidx] = np.stack([np.cos(ang), np.sin(ang)], 1)
    free = np.setdiff1d(np.arange(n), bidx)
    rhs = -(L[free][:, bidx] @ uv[bidx])
    M = L[free][:, free].tocsc()
    uv[free] = np.stack([spsolve(M, rhs[:, k]) for k in range(2)], 1)
    return ids, loc, lf, uv, ang


def disc_mesh(ang, n_inner):
    """Boundary points at the given angles on the unit circle and ~n_inner hexagonal-lattice points inside."""
    h = np.sqrt(np.pi / (max(n_inner, 1) * np.sqrt(3) / 2))
    pts = []
    for j, y in enumerate(np.arange(-1, 1 + h, h * np.sqrt(3) / 2)):
        for x in np.arange(-1 + (j % 2) * h / 2, 1 + h, h):
            if x * x + y * y < (1 - 0.45 * h) ** 2:
                pts.append((x, y))
    inner = np.array(pts) if pts else np.zeros((0, 2))
    bnd = np.stack([np.cos(ang), np.sin(ang)], 1)
    P = np.r_[bnd, inner]
    nb = len(bnd)
    for _ in range(20):
        tri = Delaunay(P).simplices
        chord = (tri < nb).all(1)
        if not chord.any():
            break
        P = np.r_[P, P[tri[chord]].mean(1)]       # a triangle of three cut-line points gets an inner point
    return P, nb, tri


def domain_locate(points, uv, lf):
    """Goatee triangle and barycentric coordinates of each disc point."""
    A, B, C = uv[lf[:, 0]], uv[lf[:, 1]], uv[lf[:, 2]]
    out_t = np.zeros(len(points), int)
    out_b = np.zeros((len(points), 3))
    for i, p in enumerate(points):
        v0, v1, v2 = B - A, C - A, p - A
        d00 = (v0 * v0).sum(1)
        d01 = (v0 * v1).sum(1)
        d11 = (v1 * v1).sum(1)
        d20 = (v2 * v0).sum(1)
        d21 = (v2 * v1).sum(1)
        den = np.where(np.abs(d00 * d11 - d01 * d01) < 1e-20, 1e-20, d00 * d11 - d01 * d01)
        v = (d11 * d20 - d01 * d21) / den
        w = (d00 * d21 - d01 * d20) / den
        u = 1 - v - w
        worst = np.minimum(np.minimum(u, v), w)
        t = int(np.argmax(worst))
        b = np.clip(np.array([u[t], v[t], w[t]]), 0, None)
        out_t[i], out_b[i] = t, b / b.sum()
    return out_t, out_b


def blend_skin(J, W, src, bary, slots):
    """Weights at blended points: per row the barycentric mix of the rows src (k, 3) of J/W, top `slots` joints."""
    Jo = np.zeros((len(src), slots), np.int64)
    Wo = np.zeros((len(src), slots))
    for i in range(len(src)):
        tot = {}
        for k in range(3):
            for j, wv in zip(J[src[i, k]], W[src[i, k]]):
                if wv > 0:
                    tot[int(j)] = tot.get(int(j), 0.0) + bary[i, k] * wv
        top = sorted(tot.items(), key=lambda kv: -kv[1])[:slots]
        s = sum(wv for _, wv in top)
        for k, (j, wv) in enumerate(top):
            Jo[i, k], Wo[i, k] = j, wv / s
    return Jo, Wo


def dense_weights(J, W, n_joints):
    D = np.zeros((len(J), n_joints))
    for k in range(J.shape[1]):
        np.add.at(D, (np.arange(len(J)), J[:, k]), W[:, k])
    return D


def edit_level(g, doc, mi, si, label, P):
    """P: parameters (dict) from t2r_goatee_split.py."""
    pr = doc['meshes'][mi]['primitives'][0]
    att = {k: g.accessor(a) for k, a in pr['attributes'].items()}
    pos = att['POSITION'].astype(np.float64)
    nrm = att['NORMAL'].astype(np.float64)
    faces = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    nv = len(pos)
    w = S.weld_ids(pos)
    nw = w.max() + 1
    wt = w[faces]
    lum = S.tex_lum(g, doc, pr, att['TEXCOORD_0'].astype(np.float64), faces)
    G, head_piece, holes, dropped = S.select_goatee(pos, faces, w, lum)
    wpos = np.zeros((nw, 3))
    wpos[w] = pos
    gw = wt[G]
    loop = boundary_loop(gw)
    in_rest = np.zeros(nw, bool)
    in_rest[wt[~G].ravel()] = True
    assert in_rest[loop].all(), 'a goatee boundary vertex is not shared with the head (open mesh edge in the goatee)'
    pinned = np.zeros(nw, bool)
    pinned[loop] = True
    wn0 = S.vertex_normals(pos, faces, w)
    # flat goatee disc and the new cap disc
    gids, gloc, glf, guv, ang = tutte(gw, loop, wpos)
    n_inner = int((P['cap_tris'][label] - len(loop) + 2) / 2)
    D, nb, dtri = disc_mesh(ang, n_inner)
    # orientation: same sign as the goatee's faces in the disc
    def area2(uvs, f):
        return np.cross(uvs[f[:, 1]] - uvs[f[:, 0]], uvs[f[:, 2]] - uvs[f[:, 0]])
    gsign = np.sign(np.median(area2(guv, glf)))
    flip = np.sign(area2(D, dtri)) != gsign
    dtri[flip] = dtri[flip][:, [0, 2, 1]]
    n_new = len(D) - nb
    # welded ids of the disc points: cut-line points are the loop's ids, inner ones new ids nw..
    did = np.r_[np.array(loop), nw + np.arange(n_new)]
    capw = did[dtri]
    # disc point -> goatee point (initial position, weights, UVs)
    t_of, b_of = domain_locate(D, guv, glf)
    gsrc_w = gids[glf[t_of]]                     # (points, 3) welded ids of the goatee triangle corners
    rep = np.full(nw, -1)
    for f in np.nonzero(G)[0]:
        for v in faces[f]:
            if rep[w[v]] < 0:
                rep[w[v]] = v
    # 1. coarse fill on the goatee's own triangles (uniform Laplacian over the original surface, the head fixed): the
    #    full chin continuing the jaw; 2. sampled at the disc points; 3. faired on the even disc mesh
    ntot = nw + n_new
    free = np.arange(nw, ntot)
    gfree = np.setdiff1d(np.unique(gw), loop)
    coarse = wpos.copy()
    coarse[gfree] = S.biharmonic(wpos, wt, gfree)
    allpos = np.r_[wpos, (b_of[nb:, :, None] * coarse[gsrc_w[nb:]]).sum(1)]
    x_s = allpos[nw:].copy()
    gpos = wpos.copy()
    gpos[pinned] += P['lift'] * wn0[pinned]
    gface = wt[G]
    bary = np.array([[a, b, 1 - a - b] for a in np.linspace(0, 1, 5) for b in np.linspace(0, 1, 5)
                     if a + b <= 1 + 1e-9])
    tgt = {}
    lam = 0.5
    inflate = np.zeros(nw)
    report_iter = 0
    Lc = laplacian(ntot, unique_edges(capw))
    fixed = np.setdiff1d(np.arange(ntot), free)
    Lr = Lc[free]
    Lf, Lk = Lr[:, free], Lr[:, fixed]
    alpha = P['fidelity']

    def solve(xpos):
        M = (Lf.T @ Lf + alpha * sparse.identity(len(free))).tolil()
        rhs = -(Lf.T @ (Lk @ xpos[fixed])) + alpha * x_s
        for k, t in tgt.items():
            M[k - nw, k - nw] += lam
            rhs[k - nw] += lam * t
        M = M.tocsc()
        out = xpos.copy()
        out[free] = np.stack([spsolve(M, rhs[:, k]) for k in range(3)], 1)
        return out

    allpos = solve(allpos)
    # where the faired cap lies in front of (or too close behind) the goatee, the goatee is inflated outward there,
    # at most max_inflate, spread one ring and blended, instead of crushing the cap (thin goatee under the lower lip)
    pts = np.einsum('kj,fjc->fkc', bary, allpos[capw]).reshape(-1, 3)
    pts = np.r_[pts, allpos[free]]
    from scipy.spatial import cKDTree
    gcen = gpos[gface].mean(1)
    fsd0, _ = S.signed_distance(pts, gpos, wn0, gface)
    need_pt = fsd0 + P['margin']
    hit = need_pt > 0
    if hit.any():
        _, near = cKDTree(gcen).query(pts[hit], k=3)
        for row, amt in zip(near, need_pt[hit]):
            for f in row:
                for v in gface[f]:
                    if not pinned[v]:
                        inflate[v] = max(inflate[v], min(amt, P['max_inflate']))
        ge = unique_edges(gface)
        for _ in range(2):                       # spread and blend one ring at a time (never above the cap)
            spread = inflate.copy()
            for a, b in ge:
                if not pinned[b]:
                    spread[b] = max(spread[b], 0.5 * inflate[a])
                if not pinned[a]:
                    spread[a] = max(spread[a], 0.5 * inflate[b])
            inflate = spread
        gpos = gpos + inflate[:, None] * wn0
    for it in range(60):
        report_iter = it
        x = allpos[free]
        sd, n = S.signed_distance(x, gpos, wn0, gface)
        push = {}
        bad = sd > -P['margin']
        for i in np.nonzero(bad)[0]:
            push[nw + i] = -(sd[i] + P['margin'] * 1.5) * n[i]
        pts = np.einsum('kj,fjc->fkc', bary, allpos[capw])
        fsd, fn = S.signed_distance(pts.reshape(-1, 3), gpos, wn0, gface)
        fsd = fsd.reshape(len(capw), -1)
        fn = fn.reshape(len(capw), -1, 3)
        viol = fsd.max(1) + P['face_margin']
        for f in np.nonzero(viol > 0)[0]:
            k = int(np.argmax(fsd[f]))
            for c in capw[f]:
                if c >= nw:
                    d = -1.5 * viol[f] * fn[f, k]
                    if c not in push or np.linalg.norm(d) > np.linalg.norm(push[c]):
                        push[c] = d
        if not push:
            break
        for c, d in push.items():
            tgt[c] = allpos[c] + d
        lam *= 1.5
        allpos = solve(allpos)
    # what the soft solve left: reported (the gates check it)
    x = allpos[free]
    sd, n = S.signed_distance(x, gpos, wn0, gface)
    pts = np.einsum('kj,fjc->fkc', bary, allpos[capw])
    fsd, _ = S.signed_distance(pts.reshape(-1, 3), gpos, wn0, gface)
    worst_face = float(fsd.max())
    residual = max(float(sd.max()) + P['margin'], worst_face + P['face_margin'], 0.0)
    # ---- assemble the primitive
    gverts = np.unique(faces[G])
    rim_src = gverts[pinned[w[gverts]]]
    dup = {int(v): nv + k for k, v in enumerate(rim_src)}
    rim_pos = pos[rim_src] + P['lift'] * wn0[w[rim_src]]
    base_cap = nv + len(rim_src)
    new_pos = np.r_[pos.copy(), rim_pos, allpos[nw:]]
    gi_v = gverts[~pinned[w[gverts]]]
    new_pos[gi_v] += inflate[w[gi_v]][:, None] * wn0[w[gi_v]]
    new_faces = faces.copy()
    new_faces[G] = np.vectorize(lambda v: dup.get(int(v), int(v)))(faces[G])
    # cap corners: cut-line ids -> an original vertex at that position used by the goatee, inner ids -> new vertices
    cap_faces = np.where(capw < nw, rep[np.minimum(capw, nw - 1)], base_cap + (capw - nw))
    assert (cap_faces >= 0).all()
    out_faces = np.r_[new_faces, cap_faces]
    # attributes of the new cap vertices from the goatee at the same disc point
    gsrc_v = rep[gsrc_w[nb:]]
    newatt = {}
    for k, v in att.items():
        if k in ('POSITION', 'NORMAL'):
            continue
        if k.startswith('JOINTS') or k.startswith('WEIGHTS'):
            continue
        if k == 'TEXCOORD_0':
            cap_uv = (b_of[nb:, :, None] * v[gsrc_v].astype(np.float64)).sum(1)
            newatt[k] = np.r_[v, v[rim_src], cap_uv.astype(v.dtype)]
        else:
            newatt[k] = np.r_[v, v[rim_src], v[gsrc_v[:, 0]]]
    sets = [('JOINTS_0', 'WEIGHTS_0')] + ([('JOINTS_1', 'WEIGHTS_1')] if 'JOINTS_1' in att else [])
    Jall = np.concatenate([att[j].astype(np.int64) for j, _ in sets], 1)
    Wall = np.concatenate([att[x].astype(np.float64) for _, x in sets], 1)
    slots = Jall.shape[1]
    njoint = len(doc['skins'][0]['joints'])
    # dense weights per welded position of head + cap, smoothed over the cap's inner vertices
    Dw = np.zeros((ntot, njoint))
    have = np.zeros(ntot, bool)
    for v in range(nv):
        if not have[w[v]]:
            Dw[w[v]] = dense_weights(Jall[v:v + 1], Wall[v:v + 1], njoint)[0]
            have[w[v]] = True
    Jb, Wb = blend_skin(Jall, Wall, gsrc_v, b_of[nb:], slots)
    Dw[nw:] = dense_weights(Jb, Wb, njoint)
    cap_edges = unique_edges(capw)
    Lc = laplacian(ntot, cap_edges)
    for _ in range(P['weight_smooth']):
        Dw[nw:] = Dw[nw:] - 0.5 * (Lc @ Dw)[nw:]
    Jc = np.argsort(-Dw[nw:], 1)[:, :slots]
    Wc = np.take_along_axis(Dw[nw:], Jc, 1)
    Wc = np.clip(Wc, 0, None)
    Wc /= Wc.sum(1, keepdims=True)
    for n, (j, x) in enumerate(sets):
        cj = Jc[:, 4 * n:4 * n + 4]
        cw = Wc[:, 4 * n:4 * n + 4]
        cj = np.where(cw > 0, cj, 0)
        newatt[j] = np.r_[att[j], att[j][rim_src], cj.astype(att[j].dtype)]
        newatt[x] = np.r_[att[x], att[x][rim_src], cw.astype(att[x].dtype)]
    # normals: cap vertices and every vertex at a cut-line position, from the head and cap faces
    head_faces = np.r_[faces[~G], cap_faces]
    w2 = S.weld_ids(new_pos)
    fnn = np.cross(new_pos[head_faces[:, 1]] - new_pos[head_faces[:, 0]],
                   new_pos[head_faces[:, 2]] - new_pos[head_faces[:, 0]])
    acc = np.zeros((w2.max() + 1, 3))
    for k in range(3):
        np.add.at(acc, w2[head_faces[:, k]], fnn)
    acc /= np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)
    new_nrm = np.r_[nrm, nrm[rim_src], np.zeros((n_new, 3))]
    renorm = np.r_[pinned[w], np.zeros(len(rim_src), bool), np.ones(n_new, bool)]
    new_nrm[renorm] = acc[w2[renorm]]
    newatt['POSITION'] = new_pos.astype(att['POSITION'].dtype)
    newatt['NORMAL'] = new_nrm.astype(att['NORMAL'].dtype)
    for k, a in pr['attributes'].items():
        g.set_accessor(a, newatt[k])
    g.set_accessor(pr['indices'], out_faces.reshape(-1))
    # shadow copy
    spr = doc['meshes'][si]['primitives'][0]
    spos = g.accessor(spr['attributes']['POSITION']).astype(np.float64)
    sfaces = g.accessor(spr['indices']).reshape(-1, 3).astype(np.int64)
    assert len(sfaces) == len(faces), (label, 'shadow face count')
    off = np.zeros((nv, 3))
    off[faces.ravel()] = spos[sfaces.ravel()] - pos[faces.ravel()]
    src_all = np.r_[np.arange(nv), rim_src, gsrc_v[:, 0]]
    for k, a in spr['attributes'].items():
        if k == 'POSITION':
            g.set_accessor(a, (new_pos + off[src_all]).astype(np.float32))
        else:
            g.set_accessor(a, newatt[k])
    g.set_accessor(spr['indices'], out_faces.reshape(-1))
    # report
    w3 = S.weld_ids(new_pos)
    lab = S.vertex_pieces(w3[out_faces], w3.max() + 1)
    tl = lab[w3[out_faces[:, 0]]]
    sd_f, _ = S.signed_distance(allpos[free], gpos, wn0, gface)
    rep_ = {
        'mesh': doc['meshes'][mi]['name'], 'shadow': doc['meshes'][si]['name'],
        'tris_before': int(len(faces)), 'tris_after': int(len(out_faces)),
        'goatee_tris': int(G.sum()), 'rim_faces_left_to_head': dropped, 'cap_tris': int(len(cap_faces)),
        'holes_filled_components': holes, 'cut_line_positions': int(len(loop)), 'cap_inner_vertices': int(n_new),
        'rim_duplicates': int(len(rim_src)), 'vertices_before': int(nv), 'vertices_after': int(len(new_pos)),
        'pieces_before': int(S.vertex_pieces(wt, nw).max() + 1), 'pieces_after': int(lab.max() + 1),
        'goatee_piece_ids': np.unique(tl[:len(faces)][G]).tolist(), 'cap_piece_ids': np.unique(tl[len(faces):]).tolist(),
        'cap_vertex_signed_distance_mm': {'max': round(float(sd_f.max()) * 1000, 3),
                                          'median': round(float(np.median(sd_f)) * 1000, 3)},
        'cap_face_sample_signed_max_mm': round(worst_face * 1000, 3),
        'soft_targets': len(tgt), 'inside_iterations': report_iter, 'goatee_inflated_mm': round(float(inflate.max()) * 1000, 3),
        'goatee_inflated_vertices': int((inflate > 0).sum()), 'inside_residual_mm': round(residual * 1000, 3),
        'weight_smooth_passes': P['weight_smooth'],
        'goatee_y': [float(pos[faces[G]][..., 1].min()), float(pos[faces[G]][..., 1].max())],
        'cap_z_max': float(allpos[nw:, 2].max()), 'goatee_z_max': float(pos[faces[G]][..., 2].max()),
    }
    meta = {'G': np.nonzero(G)[0], 'cap_face_start': len(faces), 'rim_src': rim_src,
            'rim_dup': np.arange(nv, nv + len(rim_src)), 'cap_new': np.arange(base_cap, base_cap + n_new)}
    return rep_, meta
