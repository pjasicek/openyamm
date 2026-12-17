"""T2R face graft: geometry helpers (point-triangle distance, segment-triangle crossings) and the monk's posed LOD0
(all 8 influences) for the clearance gates."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402


def point_tri_dist(P, A, B, C):
    """Distances (len(P), len(A)) and the closest points (len(P), len(A), 3), Ericson's closest-point-on-triangle."""
    P = P[:, None, :]
    ab, ac = B - A, C - A
    ap = P - A
    d1 = (ab * ap).sum(-1)
    d2 = (ac * ap).sum(-1)
    bp = P - B
    d3 = (ab * bp).sum(-1)
    d4 = (ac * bp).sum(-1)
    cp = P - C
    d5 = (ab * cp).sum(-1)
    d6 = (ac * cp).sum(-1)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    denom = np.where(np.abs(va + vb + vc) < 1e-30, 1e-30, va + vb + vc)
    v = vb / denom
    w = vc / denom
    Q = A + ab * v[..., None] + ac * w[..., None]
    # regions
    m = (d1 <= 0) & (d2 <= 0)
    Q = np.where(m[..., None], A + 0 * P, Q)
    m2 = (d3 >= 0) & (d4 <= d3)
    Q = np.where(m2[..., None], B + 0 * P, Q)
    m3 = (d6 >= 0) & (d5 <= d6)
    Q = np.where(m3[..., None], C + 0 * P, Q)
    vcm = (vc <= 0) & (d1 >= 0) & (d3 <= 0) & ~m & ~m2 & ~m3
    t = d1 / np.where(np.abs(d1 - d3) < 1e-30, 1e-30, d1 - d3)
    Q = np.where(vcm[..., None], A + ab * t[..., None], Q)
    vbm = (vb <= 0) & (d2 >= 0) & (d6 <= 0) & ~m & ~m2 & ~m3 & ~vcm
    t = d2 / np.where(np.abs(d2 - d6) < 1e-30, 1e-30, d2 - d6)
    Q = np.where(vbm[..., None], A + ac * t[..., None], Q)
    vam = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0) & ~m & ~m2 & ~m3 & ~vcm & ~vbm
    t = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < 1e-30, 1e-30, (d4 - d3) + (d5 - d6))
    Q = np.where(vam[..., None], B + (C - B) * t[..., None], Q)
    return np.linalg.norm(P - Q, axis=-1), Q


def min_dist(P, V, T, chunk=256):
    """Per point: minimum distance to the triangles (V, T), and the index of that triangle."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    out = np.empty(len(P))
    arg = np.empty(len(P), int)
    for i in range(0, len(P), chunk):
        d, _ = point_tri_dist(P[i:i + chunk], A, B, C)
        arg[i:i + chunk] = d.argmin(1)
        out[i:i + chunk] = d.min(1)
    return out, arg


def seg_tri_hits(P0, P1, V, T, chunk=512, eps=1e-9):
    """Number of triangles each segment P0[i]-P1[i] crosses (Moller-Trumbore, interior of both)."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    e1, e2 = B - A, C - A
    hits = np.zeros(len(P0), int)
    for i in range(0, len(P0), chunk):
        o = P0[i:i + chunk][:, None, :]
        dvec = (P1[i:i + chunk] - P0[i:i + chunk])[:, None, :]
        pv = np.cross(dvec, e2)
        det = (e1 * pv).sum(-1)
        ok = np.abs(det) > eps
        inv = 1.0 / np.where(ok, det, 1.0)
        tv = o - A
        u = (tv * pv).sum(-1) * inv
        qv = np.cross(tv, e1)
        v = (dvec * qv).sum(-1) * inv
        t = (e2 * qv).sum(-1) * inv
        h = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1)
        hits[i:i + chunk] = h.sum(1)
    return hits


def tri_edges(T):
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    return np.unique(np.sort(e, 1), axis=0)


def intersections(Va, Ta, Vb, Tb):
    """Edge-triangle crossings both ways between meshes a and b (0 when they do not intersect)."""
    ea = tri_edges(Ta)
    eb = tri_edges(Tb)
    return int(seg_tri_hits(Va[ea[:, 0]], Va[ea[:, 1]], Vb, Tb).sum()
               + seg_tri_hits(Vb[eb[:, 0]], Vb[eb[:, 1]], Va, Ta).sum())


class Posed:
    """A Monk primitive (mesh index `mesh`, default LOD0) of a GLB with its 8 influences, posed by glb_pose.Model
    world matrices."""

    def __init__(self, path, mesh=0):
        sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
        import glb_pose
        self.g = Glb(path)
        d = self.g.doc
        pr = d['meshes'][mesh]['primitives'][0]
        at = pr['attributes']
        self.V = self.g.accessor(at['POSITION']).astype(float)
        self.T = self.g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
        J = [self.g.accessor(at['JOINTS_0']).astype(int)]
        W = [self.g.accessor(at['WEIGHTS_0']).astype(float)]
        if 'JOINTS_1' in at:
            J.append(self.g.accessor(at['JOINTS_1']).astype(int))
            W.append(self.g.accessor(at['WEIGHTS_1']).astype(float))
        self.J = np.concatenate(J, 1)
        self.W = np.concatenate(W, 1)
        self.W /= np.maximum(self.W.sum(1, keepdims=True), 1e-12)
        self.model = glb_pose.Model(glb_pose.Glb(path))
        self.names = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]

    def pose(self, clip=None, t=0.0, idx=None):
        m = self.model
        world = m.world(m.sample(clip, t) if clip else {})
        pal = world[m.joints] @ m.inverse_binds
        idx = np.arange(len(self.V)) if idx is None else idx
        H = np.c_[self.V[idx], np.ones(len(idx))]
        M = np.einsum('vk,vkij->vij', self.W[idx], pal[self.J[idx]])
        return np.einsum('vij,vj->vi', M, H)[:, :3], world
