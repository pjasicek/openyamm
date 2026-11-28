"""Numpy toolkit for the V-C2 grip/contact fixes (no Blender): pose a runtime GLB with local-rotation overrides,
skin its LOD0 body, place rigid attachment props, and measure distances to prop and body surfaces.

Conventions follow claude_shared/gates/run_gates.py (imported for GLB reading, interpolation and skinning): world =
Z-up metres (run_gates.C @ glTF), props are placed as pose[node] @ inv(C) @ prop_rest (prop rest Z-up).
"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

GATES = Path(__file__).resolve().parents[2] / 'claude_shared' / 'gates'
sys.path.insert(0, str(GATES))
import run_gates as rg  # noqa: E402

C = rg.C
CI = np.linalg.inv(C)


def quat_to_mat(q):
    return rg.rotation(np.asarray(q, float))


def mat_to_quat(m):
    """Rotation matrix (..., 3, 3) -> quaternion xyzw (w >= 0)."""
    m = np.asarray(m, float)
    shp = m.shape[:-2]
    m = m.reshape(-1, 3, 3)
    out = np.empty((len(m), 4))
    for i, r in enumerate(m):
        t = np.trace(r)
        if t > 0:
            s = np.sqrt(t + 1.0) * 2
            out[i] = [(r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s, 0.25 * s]
        elif r[0, 0] > r[1, 1] and r[0, 0] > r[2, 2]:
            s = np.sqrt(1.0 + r[0, 0] - r[1, 1] - r[2, 2]) * 2
            out[i] = [0.25 * s, (r[0, 1] + r[1, 0]) / s, (r[0, 2] + r[2, 0]) / s, (r[2, 1] - r[1, 2]) / s]
        elif r[1, 1] > r[2, 2]:
            s = np.sqrt(1.0 + r[1, 1] - r[0, 0] - r[2, 2]) * 2
            out[i] = [(r[0, 1] + r[1, 0]) / s, 0.25 * s, (r[1, 2] + r[2, 1]) / s, (r[0, 2] - r[2, 0]) / s]
        else:
            s = np.sqrt(1.0 + r[2, 2] - r[0, 0] - r[1, 1]) * 2
            out[i] = [(r[0, 2] + r[2, 0]) / s, (r[1, 2] + r[2, 1]) / s, 0.25 * s, (r[1, 0] - r[0, 1]) / s]
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    out[out[:, 3] < 0] *= -1
    return out.reshape(*shp, 4)


def axis_angle(axis, ang):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * k + (1 - np.cos(ang)) * k @ k


def continuous(q):
    q = np.array(q, float)
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0:
            q[i] = -q[i]
    return q


class Body:
    def __init__(self, path):
        self.glb = rg.Glb(path)
        self.doc = self.glb.doc
        self.names = self.glb.names
        self.parents = self.glb.parents
        meshes = rg.load_meshes(self.glb)
        self.meshes = {m.label: m for m in meshes}
        skinned = [m for m in meshes if m.skin is not None and m.label.endswith('/colour0')]
        self.mesh = skinned[0]
        self.anims = {a['name']: a for a in self.doc['animations']}
        order, seen = [], set()

        def visit(i):
            if i in seen:
                return
            if i in self.parents:
                visit(self.parents[i])
            seen.add(i)
            order.append(i)
        for i in range(len(self.glb.nodes)):
            visit(i)
        self.order = order

    def clip_range(self, clip):
        a = self.anims[clip]
        arrays = [self.glb.accessor(s['input']).ravel() for s in a['samplers']]
        return min(x[0] for x in arrays), max(x[-1] for x in arrays)

    def local(self, clip, times):
        """Local TRS per node: dict with arrays t (T,N,3), r (T,N,4), s (T,N,3)."""
        times = np.atleast_1d(np.asarray(times, float))
        n = len(self.glb.nodes)
        T = len(times)
        t = np.zeros((T, n, 3)); r = np.zeros((T, n, 4)); s = np.ones((T, n, 3))
        for i, node in enumerate(self.glb.nodes):
            t[:, i] = node.get('translation', [0, 0, 0])
            r[:, i] = node.get('rotation', [0, 0, 0, 1])
            s[:, i] = node.get('scale', [1, 1, 1])
        if clip is not None:
            a = self.anims[clip]
            for ch in a['channels']:
                path = ch['target']['path']
                smp = a['samplers'][ch['sampler']]
                keys = self.glb.accessor(smp['input']).ravel()
                vals = rg.interpolate(keys, self.glb.accessor(smp['output']), times,
                                      smp.get('interpolation', 'LINEAR'), path == 'rotation')
                {'translation': t, 'rotation': r, 'scale': s}[path][:, ch['target']['node']] = vals
        return {'t': t, 'r': r, 's': s}

    def world(self, loc):
        t, r, s = loc['t'], loc['r'], loc['s']
        T, n = t.shape[:2]
        L = np.broadcast_to(np.eye(4), (T, n, 4, 4)).copy()
        L[:, :, :3, :3] = rg.rotation(r) * s[..., None, :]
        L[:, :, :3, 3] = t
        W = np.empty_like(L)
        for i in self.order:
            W[:, i] = W[:, self.parents[i]] @ L[:, i] if i in self.parents else C @ L[:, i]
        return W

    def pose(self, clip, times):
        return self.world(self.local(clip, times))

    def skin(self, W, mesh=None, ids=None):
        """Posed vertices (Z-up) for one pose W (N,4,4)."""
        m = mesh or self.mesh
        mats = W[m.skin_nodes] @ m.bind
        verts = m.vertices if ids is None else m.vertices[ids]
        joints = m.joints if ids is None else m.joints[ids]
        weights = m.weights if ids is None else m.weights[ids]
        out = np.zeros_like(verts)
        for k in range(weights.shape[1]):
            mm = mats[joints[:, k]]
            out += (np.einsum('nij,nj->ni', mm[:, :3, :3], verts) + mm[:, :3, 3]) * weights[:, k, None]
        return out

    def weight(self, patterns, mesh=None):
        return (mesh or self.mesh).weight(patterns)


class Prop:
    """Rigid attachment GLB: LOD0 colour mesh, rest in Z-up prop space (as run_gates)."""

    def __init__(self, path):
        self.glb = rg.Glb(path)
        meshes = [m for m in rg.load_meshes(self.glb) if '/colour' in m.label]
        self.mesh = meshes[0]
        self.rest = self.mesh.rest
        self.faces = self.mesh.faces

    def select(self, spec):
        return self.mesh.select(spec)

    def place(self, M):
        """World points of the prop for node world matrix M."""
        return rg.transform(M @ CI, self.rest)


def tri_dist(points, tris):
    """Unsigned distance of each point to each triangle; points (P,3), tris (Q,3,3) -> (P,Q)."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    p = points[:, None, :]
    ab, ac = b - a, c - a
    ap = p - a
    d1 = np.einsum('pqk,qk->pq', ap, ab); d2 = np.einsum('pqk,qk->pq', ap, ac)
    bp = p - b
    d3 = np.einsum('pqk,qk->pq', bp, ab); d4 = np.einsum('pqk,qk->pq', bp, ac)
    cp = p - c
    d5 = np.einsum('pqk,qk->pq', cp, ab); d6 = np.einsum('pqk,qk->pq', cp, ac)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    denom = va + vb + vc
    denom = np.where(np.abs(denom) < 1e-20, 1e-20, denom)
    v = vb / denom; w = vc / denom
    closest = a + v[..., None] * ab + w[..., None] * ac
    # edge / vertex regions
    m = (d1 <= 0) & (d2 <= 0); closest = np.where(m[..., None], a, closest)
    m = (d3 >= 0) & (d4 <= d3); closest = np.where(m[..., None], np.broadcast_to(b, closest.shape), closest)
    m = (d6 >= 0) & (d5 <= d6); closest = np.where(m[..., None], np.broadcast_to(c, closest.shape), closest)
    vcm = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t = np.clip(d1 / np.where(np.abs(d1 - d3) < 1e-20, 1e-20, d1 - d3), 0, 1)
    closest = np.where(vcm[..., None], a + t[..., None] * ab, closest)
    vbm = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t = np.clip(d2 / np.where(np.abs(d2 - d6) < 1e-20, 1e-20, d2 - d6), 0, 1)
    closest = np.where(vbm[..., None], a + t[..., None] * ac, closest)
    vam = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    t = np.clip((d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < 1e-20, 1e-20, (d4 - d3) + (d5 - d6)), 0, 1)
    closest = np.where(vam[..., None], b + t[..., None] * (c - b), closest)
    return np.linalg.norm(p - closest, axis=-1)


class SurfaceQ:
    """Distance queries against a triangle set (points (V,3), faces (F,3)); sign by ray parity when closed."""

    def __init__(self, verts, faces):
        self.v = np.asarray(verts, float); self.f = np.asarray(faces)
        self.tris = self.v[self.f]
        self.cent = self.tris.mean(1)
        self.rad = np.linalg.norm(self.tris - self.cent[:, None], axis=2).max(1)
        self.tree = cKDTree(self.cent)

    def unsigned(self, pts, k=24):
        pts = np.atleast_2d(pts)
        k = min(k, len(self.f))
        _, idx = self.tree.query(pts, k=k)
        idx = np.atleast_2d(idx).reshape(len(pts), -1)
        out = np.empty(len(pts))
        for s in range(0, len(pts), 256):
            P = pts[s:s + 256]; I = idx[s:s + 256]
            d = np.array([tri_dist(P[j:j + 1], self.tris[I[j]])[0].min() for j in range(len(P))])
            out[s:s + 256] = d
        return out

    def inside(self, pts, direction=(0.5773, 0.5774, 0.5773)):
        """Ray parity (Moller-Trumbore) along +direction; majority of three directions."""
        pts = np.atleast_2d(pts)
        votes = np.zeros(len(pts), int)
        dirs = [np.array(direction), np.array([-0.3, 0.8, -0.52]), np.array([0.71, -0.2, -0.67])]
        a, b, c = self.tris[:, 0], self.tris[:, 1], self.tris[:, 2]
        e1, e2 = b - a, c - a
        for d in dirs:
            d = d / np.linalg.norm(d)
            h = np.cross(d, e2)
            det = np.einsum('qk,qk->q', e1, h)
            ok = np.abs(det) > 1e-12
            inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
            for s in range(0, len(pts), 512):
                P = pts[s:s + 512]
                sv = P[:, None, :] - a[None]
                u = np.einsum('pqk,qk->pq', sv, h) * inv
                q = np.cross(sv, e1[None])
                v = np.einsum('qk,pqk->pq', np.broadcast_to(d, e1.shape), q) * inv
                t = np.einsum('qk,pqk->pq', e2, q) * inv
                hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-9)
                votes[s:s + 512] += hit.sum(1) % 2
        return votes >= 2

    def signed(self, pts):
        d = self.unsigned(pts)
        return np.where(self.inside(pts), -d, d)


def hand_ids(body, side, wmin=0.3, mesh=None):
    m = mesh or body.mesh
    return np.flatnonzero(m.weight([f'B_{side}_Hand', f'B_{side}_Finger*']) > wmin)


def digit_ids(body, side, digit, wmin=0.3, mesh=None):
    m = mesh or body.mesh
    pat = [f'B_{side}_Hand'] if digit == 'palm' else [f'B_{side}_Finger{digit}*']
    return np.flatnonzero(m.weight(pat) > wmin)


def surface_samples(verts, faces, n_per=6, seed=0):
    rng = np.random.default_rng(seed)
    tris = verts[faces]
    u = rng.random((len(faces), n_per, 2))
    flip = u.sum(2) > 1
    u[flip] = 1 - u[flip]
    pts = tris[:, None, 0] + u[..., :1] * (tris[:, None, 1] - tris[:, None, 0]) + u[..., 1:] * (tris[:, None, 2] - tris[:, None, 0])
    return pts.reshape(-1, 3), np.repeat(np.arange(len(faces)), n_per)


def splat(layers, frame, path, size=360, span=0.3, center=None):
    """layers: list of (points (N,3) world, rgb). frame: 3x3 rows = view axes (right, up, toward viewer).
    Writes three views side by side: front (frame), side (rotated 90 about up), top."""
    from PIL import Image, ImageDraw
    frame = np.asarray(frame, float)
    allp = np.concatenate([p for p, _ in layers])
    c = allp.mean(0) if center is None else np.asarray(center)
    views = [frame, np.array([frame[2], frame[1], -frame[0]]), np.array([frame[0], -frame[2], frame[1]])]
    img = Image.new('RGB', (size * 3, size), (250, 250, 250))
    for k, V in enumerate(views):
        buf = np.full((size, size), -1e9); col = np.full((size, size, 3), 250, np.uint8)
        for pts, rgb in layers:
            q = (pts - c) @ V.T
            x = ((q[:, 0] / span + 0.5) * size).astype(int); y = ((0.5 - q[:, 1] / span) * size).astype(int)
            z = q[:, 2]
            ok = (x >= 1) & (x < size - 1) & (y >= 1) & (y < size - 1)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    xx, yy = x[ok] + dx, y[ok] + dy; zz = z[ok]
                    order = np.argsort(zz)
                    xx, yy, zz = xx[order], yy[order], zz[order]
                    sel = zz > buf[yy, xx]
                    buf[yy[sel], xx[sel]] = zz[sel]
                    shade = np.clip(0.55 + 0.45 * (zz[sel] - zz.min()) / max(np.ptp(zz), 1e-9), 0, 1)
                    col[yy[sel], xx[sel]] = (np.array(rgb)[None] * shade[:, None]).astype(np.uint8)
        img.paste(Image.fromarray(col), (k * size, 0))
    d = ImageDraw.Draw(img)
    for k, lab in enumerate(['front', 'side', 'top']):
        d.text((k * size + 4, 4), lab, fill=(0, 0, 0))
    img.save(path)
