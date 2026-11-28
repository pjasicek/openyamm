"""Signed distance to a rigid prop on a voxel grid, with the shared gate's inside rule (claude_shared/gates/run_gates.py
Surface.signed), so grip solves measure what the gate measures.

- vertices are welded by position (as the gate does for unskinned props);
- closed meshes: ray parity; open meshes: inside only when the point lies behind its nearest face
  (normal . (p - closest) < -0.7 |p - closest|) and, for at least two of three directions, rays both ways cross that
  face's connected component an odd number of times (the gate's "pair_inside" vote).
Rays run along the three grid axes (scanline parity on the voxel columns); unsigned distance comes from dense surface
samples (spacing well under the grid step). Query by trilinear interpolation.
"""
import numpy as np
from scipy.spatial import cKDTree


def _components(nv, faces):
    parent = np.arange(nv)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for f in faces:
        ra, rb, rc = find(f[0]), find(f[1]), find(f[2])
        parent[rb] = ra; parent[find(rc)] = ra
    roots = np.array([find(i) for i in range(nv)])
    _, comp = np.unique(roots, return_inverse=True)
    return comp


class GridSDF:
    def __init__(self, rest, faces, lo, hi, step=0.0008, spacing=0.0003):
        rest = np.asarray(rest, float)
        key, first, weld = np.unique(np.round(rest, 7), axis=0, return_index=True, return_inverse=True)
        v = rest[first]; f = weld.reshape(-1)[np.asarray(faces)]
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
        _, cnt = np.unique(e, axis=0, return_counts=True)
        self.closed = bool(np.all(cnt == 2))
        vcomp = _components(len(v), f)
        fcomp = vcomp[f[:, 0]]
        self.ncomp = int(fcomp.max()) + 1
        self.lo = np.asarray(lo, float) + 0.000137; self.step = step
        self.shape = tuple(np.ceil((np.asarray(hi) - self.lo) / step).astype(int) + 1)
        tris = v[f]
        nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        area = 0.5 * np.linalg.norm(nrm, axis=1)
        nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-15)
        # dense samples
        n_per = np.maximum(1, np.ceil(area / spacing ** 2)).astype(int)
        rng = np.random.default_rng(3)
        pts, fid = [v], [np.full(len(v), -1)]
        for k in np.unique(n_per):
            sel = np.flatnonzero(n_per == k)
            u = rng.random((len(sel), k, 2)); fl = u.sum(2) > 1; u[fl] = 1 - u[fl]
            t = tris[sel]
            p = t[:, None, 0] + u[..., :1] * (t[:, None, 1] - t[:, None, 0]) + u[..., 1:] * (t[:, None, 2] - t[:, None, 0])
            pts.append(p.reshape(-1, 3)); fid.append(np.repeat(sel, k))
        S = np.concatenate(pts); F = np.concatenate(fid)
        keep = F >= 0                                  # vertices carry no single normal: use face samples only
        S, F = S[keep], F[keep]
        tree = cKDTree(S)
        ax = [self.lo[i] + step * np.arange(self.shape[i]) for i in range(3)]
        G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
        d, j = tree.query(G, workers=-1)
        near_f = F[j]
        ndot = np.einsum('ij,ij->i', G - S[j], nrm[near_f])
        # scanline parity per axis, one component at a time (memory: one int32 grid per step)
        self._hits = [self._hits_axis(a, fcomp, tris) for a in range(3)]
        comp_near = fcomp[near_f].reshape(self.shape)
        votes = np.zeros(self.shape, np.int8)
        closed_par = [np.zeros(self.shape, bool) for _ in range(3)]
        for comp_id in range(self.ncomp):
            sel_pts = comp_near == comp_id
            for a in range(3):
                comp, uu, vv, kk = self._hits[a]
                take = comp == comp_id
                if not take.any():
                    continue
                b, c = [x for x in range(3) if x != a]
                shp = list(self.shape); shp[a] += 1
                D = np.zeros(shp, np.int32)
                i0 = [None] * 3; i1 = [None] * 3
                i0[a] = np.zeros(take.sum(), int); i1[a] = kk[take]
                i0[b] = i1[b] = uu[take]; i0[c] = i1[c] = vv[take]
                np.add.at(D, tuple(i0), 1); np.add.at(D, tuple(i1), -1)
                sl = [slice(None)] * 3; sl[a] = slice(0, self.shape[a])
                fpar = (np.cumsum(D, axis=a)[tuple(sl)] % 2).astype(bool)
                if self.closed:
                    closed_par[a] ^= fpar
                    continue
                tot = np.zeros((self.shape[b], self.shape[c]), np.int32)
                np.add.at(tot, (uu[take], vv[take]), 1)
                tpar = np.expand_dims(tot % 2 == 1, a)
                bpar = fpar ^ tpar                      # backward parity = total - forward (mod 2)
                votes += (sel_pts & fpar & bpar).astype(np.int8)
        d = d.reshape(self.shape); ndot = ndot.reshape(self.shape)
        if self.closed:
            inside = (closed_par[0].astype(int) + closed_par[1] + closed_par[2]) >= 2
        else:
            inside = (ndot < -0.7 * d) & (votes >= 2)
        self.sdf = np.where(inside, -d, d).astype(np.float32)
        self.near_n = None

    def _hits_axis(self, a, fcomp, tris):
        """All crossings of grid columns along axis a: (component, u, v, k = first grid index past the hit)."""
        step = self.step
        b, c = [x for x in range(3) if x != a]
        out = [[], [], [], []]
        for ti in range(len(tris)):
            T = tris[ti]
            ulo = max(int(np.ceil((T[:, b].min() - self.lo[b]) / step)), 0)
            uhi = min(int(np.floor((T[:, b].max() - self.lo[b]) / step)), self.shape[b] - 1)
            vlo = max(int(np.ceil((T[:, c].min() - self.lo[c]) / step)), 0)
            vhi = min(int(np.floor((T[:, c].max() - self.lo[c]) / step)), self.shape[c] - 1)
            if ulo > uhi or vlo > vhi:
                continue
            uu, vv = np.meshgrid(np.arange(ulo, uhi + 1), np.arange(vlo, vhi + 1), indexing='ij')
            uu = uu.ravel(); vv = vv.ravel()
            pb = self.lo[b] + step * uu; pc = self.lo[c] + step * vv
            x0, y0 = T[0, b], T[0, c]; x1, y1 = T[1, b], T[1, c]; x2, y2 = T[2, b], T[2, c]
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-18:
                continue
            l0 = ((y1 - y2) * (pb - x2) + (x2 - x1) * (pc - y2)) / den
            l1 = ((y2 - y0) * (pb - x2) + (x0 - x2) * (pc - y2)) / den
            l2 = 1 - l0 - l1
            ins = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
            if not ins.any():
                continue
            coord = l0[ins] * T[0, a] + l1[ins] * T[1, a] + l2[ins] * T[2, a]
            k = np.clip(np.ceil((coord - self.lo[a]) / step).astype(int), 0, self.shape[a])
            out[0].append(np.full(ins.sum(), fcomp[ti])); out[1].append(uu[ins]); out[2].append(vv[ins]); out[3].append(k)
        return [np.concatenate(x) if x else np.zeros(0, int) for x in out]

    def _column_total(self, a):
        comp, uu, vv, kk = self._hits[a]
        b, c = [x for x in range(3) if x != a]
        tot = np.zeros((self.ncomp, self.shape[b], self.shape[c]), np.int32)
        np.add.at(tot, (comp, uu, vv), 1)
        exp = np.expand_dims(tot, 1 + a)
        reps = [1, 1, 1, 1]; reps[1 + a] = self.shape[a]
        return np.tile(exp, reps)

    def sd(self, x):
        x = np.asarray(x, float)
        shp = x.shape[:-1]
        q = (x.reshape(-1, 3) - self.lo) / self.step
        i0 = np.floor(q).astype(int)
        out = np.full(len(q), 0.05)
        ok = np.all((i0 >= 0) & (i0 < np.array(self.shape) - 1), axis=1)
        if ok.any():
            i = i0[ok]; f = q[ok] - i
            acc = np.zeros(ok.sum())
            for dx in (0, 1):
                for dy in (0, 1):
                    for dz in (0, 1):
                        w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                        acc += w * self.sdf[i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz]
            out[ok] = acc
        return out.reshape(shp)

    def grad(self, x, h=None):
        h = h or self.step
        x = np.atleast_2d(np.asarray(x, float))
        g = np.stack([(self.sd(x + h * e) - self.sd(x - h * e)) / (2 * h) for e in np.eye(3)], -1)
        return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-12)


class ExactSigned:
    """The gate's signed distance evaluated exactly per point (slow; for verification and final checks)."""

    def __init__(self, rest, faces, all_faces=None):
        """all_faces: the whole mesh's faces when `faces` is a subset (the gate takes components from the whole
        mesh, so a ray counts every subset face of the same whole-mesh component)."""
        import fistkit
        rest = np.asarray(rest, float)
        _, first, weld = np.unique(np.round(rest, 7), axis=0, return_index=True, return_inverse=True)
        v = rest[first]; f = weld.reshape(-1)[np.asarray(faces)]
        good = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
        f = f[good]
        e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
        _, cnt = np.unique(e, axis=0, return_counts=True)
        self.closed = bool(np.all(cnt == 2))
        if all_faces is not None:
            fa = weld.reshape(-1)[np.asarray(all_faces)]
            self.fcomp = _components(len(v), fa)[f[:, 0]]
        else:
            self.fcomp = _components(len(v), f)[f[:, 0]]
        self.tris = v[f]
        n = np.cross(self.tris[:, 1] - self.tris[:, 0], self.tris[:, 2] - self.tris[:, 0])
        self.n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)
        self.q = fistkit.SurfaceQ(v, f)
        self.lo = v.min(0); self.hi = v.max(0)

    def closest(self, pts, k=32):
        """Nearest triangle per point (batched over points x k candidate triangles by centroid)."""
        pts = np.atleast_2d(pts)
        k = min(k, len(self.tris))
        _, idx = self.q.tree.query(pts, k=k, workers=-1)
        idx = idx.reshape(len(pts), k)
        d = np.empty(len(pts)); fi = np.empty(len(pts), int)
        for s in range(0, len(pts), 4096):
            I = idx[s:s + 4096]
            dd = _pt_tri_dist(pts[s:s + 4096], self.tris[I])
            m = np.argmin(dd, axis=1)
            d[s:s + 4096] = dd[np.arange(len(I)), m]; fi[s:s + 4096] = I[np.arange(len(I)), m]
        return d, fi

    def signed(self, pts):
        pts = np.atleast_2d(np.asarray(pts, float))
        out = np.full(len(pts), np.inf)
        cand = np.flatnonzero(((pts >= self.lo - 1e-7) & (pts <= self.hi + 1e-7)).all(1))
        if not len(cand):
            return out
        d, fi = self.closest(pts[cand])
        out[cand] = d
        # closest point direction test (normal of the nearest face, as the BVH returns)
        dirs = [np.array(x) / np.linalg.norm(x) for x in [(.932, .217, .291), (-.313, .901, .299), (.243, -.372, .896)]]
        if self.closed:
            votes = np.zeros(len(cand), int)
            for dv in dirs[:1]:
                votes += _parity(self.tris, pts[cand], dv)
            inside = votes > 0
        else:
            # point minus closest point along the face normal
            T = self.tris[fi]
            ndot = np.einsum('ij,ij->i', pts[cand] - T[:, 0], self.n[fi])   # signed plane distance
            behind = ndot < -0.7 * d
            inside = np.zeros(len(cand), bool)
            bi = np.flatnonzero(behind)
            comps = self.fcomp[fi[bi]]
            for comp in np.unique(comps):
                sel = bi[comps == comp]
                tr = self.tris[self.fcomp == comp]
                votes = np.zeros(len(sel), int)
                for dv in dirs:
                    votes += _parity(tr, pts[cand[sel]], dv) & _parity(tr, pts[cand[sel]], -dv)
                inside[sel] = votes >= 2
        out[cand] = np.where(inside, -d, d)
        return out


def _parity(tris, pts, direction):
    e1 = tris[:, 1] - tris[:, 0]; e2 = tris[:, 2] - tris[:, 0]
    h = np.cross(direction, e2); det = np.sum(e1 * h, axis=1)
    good = np.abs(det) > 1e-12 * np.linalg.norm(e1, axis=1) * np.linalg.norm(e2, axis=1)
    inv = np.divide(1., det, out=np.zeros_like(det), where=good)
    co = [h * inv[:, None], np.cross(e1, direction) * inv[:, None], np.cross(e1, e2) * inv[:, None]]
    off = [np.sum(tris[:, 0] * c, axis=1) for c in co]
    res = np.empty(len(pts), bool)
    for s in range(0, len(pts), 128):
        bt = pts[s:s + 128]
        u, v, t = [bt @ c.T - o for c, o in zip(co, off)]
        valid = good & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-7)
        cnt = np.zeros(len(bt), int)
        for sg in (-1, 1):
            ds = np.sort(np.where(valid & (det * sg > 0), t, np.inf), axis=1)
            cnt += np.isfinite(ds[:, 0]).astype(int)
            cnt += np.sum(np.isfinite(ds[:, 1:]) & (ds[:, 1:] > ds[:, :-1] + 1e-7), axis=1)
        res[s:s + len(bt)] = cnt % 2
    return res


class MultiSDF:
    """Fine grid where it covers the point, else a coarse grid, else outside."""

    def __init__(self, fine, coarse):
        self.fine, self.coarse = fine, coarse

    def _inside(self, g, x):
        q = (x - g.lo) / g.step
        return np.all((q >= 0) & (q < np.array(g.shape) - 1), axis=-1)

    def sd(self, x):
        x = np.asarray(x, float)
        out = self.coarse.sd(x)
        m = self._inside(self.fine, x)
        if m.any():
            out[m] = self.fine.sd(x[m])
        return out

    def grad(self, x, h=None):
        x = np.atleast_2d(np.asarray(x, float))
        h = h or self.fine.step
        g = np.stack([(self.sd(x + h * e) - self.sd(x - h * e)) / (2 * h) for e in np.eye(3)], -1)
        return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-12)


def _pt_tri_dist(p, T):
    """Distance from points p (P,3) to their own candidate triangles T (P,K,3,3)."""
    a, b, c = T[..., 0, :], T[..., 1, :], T[..., 2, :]
    p = p[:, None, :]
    ab, ac, ap = b - a, c - a, p - a
    d1 = np.sum(ab * ap, -1); d2 = np.sum(ac * ap, -1)
    bp = p - b; d3 = np.sum(ab * bp, -1); d4 = np.sum(ac * bp, -1)
    cp = p - c; d5 = np.sum(ab * cp, -1); d6 = np.sum(ac * cp, -1)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    den = va + vb + vc; den = np.where(np.abs(den) < 1e-30, 1e-30, den)
    v = vb / den; w = vc / den
    cl = a + v[..., None] * ab + w[..., None] * ac
    def sel(mask, val):
        return np.where(mask[..., None], val, cl)
    cl = sel((d1 <= 0) & (d2 <= 0), a)
    cl = sel((d3 >= 0) & (d4 <= d3), b)
    cl = sel((d6 >= 0) & (d5 <= d6), c)
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t = np.clip(d1 / np.where(np.abs(d1 - d3) < 1e-30, 1e-30, d1 - d3), 0, 1)
    cl = sel(m, a + t[..., None] * ab)
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t = np.clip(d2 / np.where(np.abs(d2 - d6) < 1e-30, 1e-30, d2 - d6), 0, 1)
    cl = sel(m, a + t[..., None] * ac)
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    den2 = (d4 - d3) + (d5 - d6)
    t = np.clip((d4 - d3) / np.where(np.abs(den2) < 1e-30, 1e-30, den2), 0, 1)
    cl = sel(m, b + t[..., None] * (c - b))
    return np.linalg.norm(p - cl, axis=-1)


class HybridSDF:
    """Grid value far from the surface, the gate's exact rule near it (thin blades a grid cannot resolve)."""

    def __init__(self, grid, exact, band=0.006):
        self.grid, self.exact, self.band = grid, exact, band

    def sd(self, x):
        x = np.asarray(x, float)
        shp = x.shape[:-1]
        x = x.reshape(-1, 3)
        out = self.grid.sd(x)
        near = np.abs(out) < self.band
        if near.any():
            e = self.exact.signed(x[near])
            out[near] = np.where(np.isfinite(e), e, out[near])
        return out.reshape(shp)

    def grad(self, x, h=0.0005):
        x = np.atleast_2d(np.asarray(x, float))
        g = np.stack([(self.sd(x + h * e) - self.sd(x - h * e)) / (2 * h) for e in np.eye(3)], -1)
        return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-12)
