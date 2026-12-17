"""T2R goatee split (lane B1, 2026-12-12, orchestrator ruling (b)): the djinn's sculpted goatee becomes its own
connected shell and a chin cap closes the hole it leaves in the head surface, on LOD0 (Body.002) and LOD1 (Body_LOD1)
and their shadow copies. LOD2/3 are left for lod_repair. Clips, skin and every other mesh untouched.

Per colour LOD:
- Goatee faces G: the head piece's faces below the lower lip (centre y < --ycut) whose base colour texel (tier A
  material, centre of the face) is beard-dark (luminance < --lum), edge-connected to the goatee tip; then the outline
  is cleaned (faces with one G neighbour leave, faces with two or more join, enclosed non-G holes fill). Faces of G
  with all three corners on the cut line stay with the head.
- Goatee: G's faces in their slots; their cut-line corners on duplicates lifted --lift (0.3 mm) outward along the
  welded surface normal, so the goatee shares no position with the head (its own piece in the dump's welded
  numbering) and its edge sits just in front of the cap's.
- Cap (v2, scripts/t2r_goatee_cap2.py): an even disc mesh of about --cap-tris0 / --cap-tris1 triangles on the head's
  own cut-line vertices, smoothly filled, kept behind the goatee (--margin per vertex, --face-margin per face sample),
  skinned from the goatee at the same disc point and smoothed (--weight-smooth passes).
- Faces: the original faces in their order (goatee in its slots), the cap appended.
- Shadow copy: rebuilt from the new colour primitive (positions + the source vertex's shadow offset).

Usage: t2r_goatee_split.py <base glb> <out glb> [--report out.json] [--ycut 1.797] [--lum 60] [--lift 0.0003]
       [--margin 0.0015] [--face-margin 0.0002] [--cap-tris0 380] [--cap-tris1 56] [--weight-smooth 40]
       [--max-inflate 0.001]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402


def opt(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


YCUT = opt('--ycut', 1.797)
LUM = opt('--lum', 60.0)
LIFT = opt('--lift', 0.0003)
MARGIN = opt('--margin', 0.0015)
FACE_MARGIN = opt('--face-margin', 0.0002)
CAP_TRIS = {'LOD0': int(opt('--cap-tris0', 380)), 'LOD1': int(opt('--cap-tris1', 56))}
WEIGHT_SMOOTH = int(opt('--weight-smooth', 40))
MAX_INFLATE = opt('--max-inflate', 0.001)
FIDELITY = opt('--fidelity', 0.1)


def weld_ids(pos):
    _, w = np.unique(np.round(pos, 7), axis=0, return_inverse=True)
    return w.ravel()


def face_adj(wt):
    e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
    e.sort(1)
    f = np.tile(np.arange(len(wt)), 3)
    order = np.lexsort((e[:, 1], e[:, 0]))
    e, f = e[order], f[order]
    same = (e[1:] == e[:-1]).all(1)
    a, b = f[:-1][same], f[1:][same]
    n = len(wt)
    return sparse.coo_matrix((np.ones(len(a) * 2), (np.r_[a, b], np.r_[b, a])), shape=(n, n)).tocsr()


def edge_counts(wt):
    e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
    e.sort(1)
    u, inv, cnt = np.unique(e, axis=0, return_inverse=True, return_counts=True)
    return e, cnt[inv.ravel()]


def vertex_pieces(wt, n):
    r = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    c = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)), directed=False)
    return lab


def closest_on_triangles(points, a, b, c):
    """Closest points of points[:, None] on triangles (a, b, c)[:, k] (Ericson 5.1.5): distance, barycentric."""
    ab, ac, ap = b - a, c - a, points[:, None] - a
    d1, d2 = (ab * ap).sum(-1), (ac * ap).sum(-1)
    bp, cp = points[:, None] - b, points[:, None] - c
    d3, d4 = (ab * bp).sum(-1), (ac * bp).sum(-1)
    d5, d6 = (ab * cp).sum(-1), (ac * cp).sum(-1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-30, 1e-30, va + vb + vc)
    v, w = vb / den, vc / den
    bary = np.stack([1 - v - w, v, w], -1)
    t_ab = np.clip(d1 / np.where(d1 - d3 == 0, 1e-30, d1 - d3), 0, 1)
    t_ac = np.clip(d2 / np.where(d2 - d6 == 0, 1e-30, d2 - d6), 0, 1)
    t_bc = np.clip((d4 - d3) / np.where((d4 - d3) + (d5 - d6) == 0, 1e-30, (d4 - d3) + (d5 - d6)), 0, 1)
    for mask, value in [
            ((va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0), np.stack([np.zeros_like(t_bc), 1 - t_bc, t_bc], -1)),
            ((vb <= 0) & (d2 >= 0) & (d6 <= 0), np.stack([1 - t_ac, np.zeros_like(t_ac), t_ac], -1)),
            ((vc <= 0) & (d1 >= 0) & (d3 <= 0), np.stack([1 - t_ab, t_ab, np.zeros_like(t_ab)], -1)),
            ((d6 >= 0) & (d5 <= d6), np.broadcast_to([0.0, 0.0, 1.0], bary.shape)),
            ((d3 >= 0) & (d4 <= d3), np.broadcast_to([0.0, 1.0, 0.0], bary.shape)),
            ((d1 <= 0) & (d2 <= 0), np.broadcast_to([1.0, 0.0, 0.0], bary.shape))]:
        bary = np.where(mask[..., None], value, bary)
    closest = bary[..., :1] * a + bary[..., 1:2] * b + bary[..., 2:] * c
    return np.linalg.norm(points[:, None] - closest, axis=-1), bary


def signed_distance(points, vpos, vnrm, faces):
    """Signed distance of points to an open surface: negative behind it (against its interpolated normals)."""
    cen = vpos[faces].mean(1)
    K = min(16, len(faces))
    _, cand = cKDTree(cen).query(points, k=K)
    dist, bary = closest_on_triangles(points, vpos[faces[cand, 0]], vpos[faces[cand, 1]], vpos[faces[cand, 2]])
    best = np.argmin(dist, 1)
    rows = np.arange(len(points))
    f = faces[cand[rows, best]]
    b = bary[rows, best]
    q = (b[:, :, None] * vpos[f]).sum(1)
    n = (b[:, :, None] * vnrm[f]).sum(1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return np.sign(((points - q) * n).sum(1)) * dist[rows, best], n


def tex_lum(g, doc, pr, uv, faces):
    mat = doc['materials'][pr['material']]
    im = np.asarray(g.image(doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
                    .convert('RGB')).astype(float)
    c = uv[faces].mean(1)
    x = np.clip((c[:, 0] % 1 * im.shape[1]).astype(int), 0, im.shape[1] - 1)
    y = np.clip((c[:, 1] % 1 * im.shape[0]).astype(int), 0, im.shape[0] - 1)
    return im[y, x] @ np.array([0.299, 0.587, 0.114])


def select_goatee(pos, faces, w, lum):
    wt = w[faces]
    adj = face_adj(wt)
    cen = pos[faces].mean(1)
    vlab = vertex_pieces(wt, w.max() + 1)
    tl = vlab[wt[:, 0]]
    zone = (cen[:, 1] > 1.68) & (cen[:, 1] < YCUT) & (np.abs(cen[:, 0]) < 0.08) & (cen[:, 2] > 0.05)
    head_piece = np.bincount(tl[zone]).argmax()
    zone &= tl == head_piece
    cand = zone & (lum < LUM)
    # outline clean-up inside the zone: faces with <= 1 G neighbour leave, faces with >= 2 join (until stable)
    for _ in range(20):
        nb = adj @ cand.astype(float)
        new = cand.copy()
        new[cand & (nb <= 1)] = False
        new[zone & ~cand & (nb >= 2)] = True
        if (new == cand).all():
            break
        cand = new
    # the component holding the lowest face (the tip)
    idx = np.nonzero(cand)[0]
    _, lab = connected_components(adj[idx][:, idx], directed=False)
    tip = np.argmin(cen[idx, 1])
    G = np.zeros(len(faces), bool)
    G[idx[lab == lab[tip]]] = True
    # enclosed holes: components of the head piece's other faces, all but the largest
    rest = np.nonzero((tl == head_piece) & ~G)[0]
    _, lab2 = connected_components(adj[rest][:, rest], directed=False)
    sizes = np.bincount(lab2)
    G[rest[lab2 != sizes.argmax()]] = True
    # faces whose three corners all lie on the cut line would be the same face in the cap (no free corner to sink),
    # so the cap would show there: they stay with the head (repeat until none is left)
    nw = w.max() + 1
    dropped = 0
    for _ in range(50):
        in_rest = np.zeros(nw, bool)
        in_rest[wt[~G].ravel()] = True
        all_cut = G & in_rest[wt].all(1)
        if not all_cut.any():
            break
        dropped += int(all_cut.sum())
        G[all_cut] = False
    return G, int(head_piece), int((sizes.size - 1)), dropped


def vertex_normals(pos, faces, w):
    fn = np.cross(pos[faces[:, 1]] - pos[faces[:, 0]], pos[faces[:, 2]] - pos[faces[:, 0]])
    acc = np.zeros((w.max() + 1, 3))
    for k in range(3):
        np.add.at(acc, w[faces[:, k]], fn)
    return acc / np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)


def biharmonic(wpos, wt, free):
    """Positions of the free welded vertices minimising |L x|^2 (uniform Laplacian over the whole welded surface)."""
    n = len(wpos)
    e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
    e = np.unique(np.sort(e, 1), axis=0)
    A = sparse.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])),
                          shape=(n, n)).tocsr()
    A.data[:] = 1.0
    deg = np.asarray(A.sum(1)).ravel()
    L = sparse.identity(n) - sparse.diags(1.0 / np.maximum(deg, 1)) @ A
    L = L.tocsr()
    fixed = np.setdiff1d(np.arange(n), free)
    Lf, Lk = L[:, free], L[:, fixed]
    M = (Lf.T @ Lf).tocsc()
    rhs = -(Lf.T @ (Lk @ wpos[fixed]))
    return np.stack([spsolve(M, rhs[:, k]) for k in range(3)], 1)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    g = Glb(src)
    doc = g.doc
    names = [m['name'] for m in doc['meshes']]
    body = names.index('Body.002')
    extras = doc['meshes'][body]['extras']
    lods, shadows = extras['openyamm_lods'], extras['openyamm_shadow_lods']
    reps, metas = [], {}
    for level, (mi, si) in enumerate([(body, shadows[0]), (lods[0], shadows[1])]):
        import t2r_goatee_cap2 as CAP
        params = {'lift': LIFT, 'margin': MARGIN, 'face_margin': FACE_MARGIN, 'cap_tris': CAP_TRIS,
                  'weight_smooth': WEIGHT_SMOOTH, 'max_inflate': MAX_INFLATE, 'fidelity': FIDELITY}
        rep, meta = CAP.edit_level(g, doc, mi, si, f'LOD{level}', params)
        reps.append(rep)
        for k, v in meta.items():
            metas[f'lod{level}_{k}'] = v
    g.save(dst)
    out = {'source': src, 'out': dst, 'params': {'ycut': YCUT, 'lum': LUM, 'lift': LIFT, 'margin': MARGIN, 'face_margin': FACE_MARGIN,
                                                 'cap_tris': CAP_TRIS, 'weight_smooth': WEIGHT_SMOOTH,
                                                 'max_inflate': MAX_INFLATE, 'fidelity': FIDELITY},
           'levels': reps}
    print(json.dumps(out, indent=1))
    if '--report' in sys.argv:
        rp = sys.argv[sys.argv.index('--report') + 1]
        Path(rp).write_text(json.dumps(out, indent=1) + '\n')
        np.savez(rp.replace('.json', '_meta.npz'), **metas)
    print('WROTE', dst)


if __name__ == '__main__':
    main()
