"""M342. Highwayman's pose-aware reducer with Imp seam and painted chart checks.
Use exact corner attributes and score each group once, saving three checkpoints.
"""
import heapq
import numpy as np
from scipy.spatial import cKDTree

W5 = 3.0
MAXW = .4
TEX_MAX, TEX_MEAN = 60, 22
TEX_BARY = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 1, 0], [0, 1, 1], [1, 0, 1]], float)
TEX_BARY /= TEX_BARY.sum(1, keepdims=True)


def cross2(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def tri_normals(X, T):
    n = np.cross(X[..., T[:, 1], :] - X[..., T[:, 0], :], X[..., T[:, 2], :] - X[..., T[:, 0], :])
    return n


CHART = {}
_k = 12; _i, _j = np.meshgrid(np.arange(_k + 1), np.arange(_k + 1)); _m = _i + _j <= _k
CHART_W = np.stack([_i[_m], _j[_m], _k - _i[_m] - _j[_m]], 1) / _k


def chart_masks(prims, res=2048, dil=2):
    """Rasterise the source charts with the same two-texel allowance as the UV audit."""
    from PIL import Image, ImageDraw
    from scipy import ndimage
    out = {}
    for pr in prims:
        im = Image.new('L', (res, res)); d = ImageDraw.Draw(im); U = pr['TEXCOORD_0'].astype(np.float64)
        for t in pr['T']:
            d.polygon([tuple(U[k] * res) for k in t], fill=255)
        out[pr['material']] = ndimage.binary_dilation(np.asarray(im) > 0, iterations=dil)
    return out


def quality(p):
    a = np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2
    s = ((p[1] - p[0]) ** 2).sum() + ((p[2] - p[1]) ** 2).sum() + ((p[0] - p[2]) ** 2).sum()
    return 4 * np.sqrt(3) * a / max(s, 1e-20)


def deviation(points, patch):
    """Largest distance to the replacement fan over all poses, in metres."""
    relative = patch - points[:, None, None, :]
    edges = np.roll(relative, -1, axis=2) - relative
    along = -(relative * edges).sum(-1) / np.maximum((edges*edges).sum(-1), 1e-20)
    closest = relative + edges * along.clip(0, 1)[..., None]
    d2 = (closest*closest).sum(-1).min(-1)
    normal = np.cross(edges[:,:,0], edges[:,:,1])
    inside = (np.cross(relative, edges) * normal[:,:,None]).sum(-1).min(-1) >= 0
    plane = (relative[:,:,0] * normal).sum(-1)**2 / np.maximum((normal*normal).sum(-1), 1e-20)
    return np.sqrt(np.where(inside, plane, d2).min(1).max())


class Prim:
    def __init__(self, name, P, UV, T, J, Wt, posed, keep_face, lockv=None, tex=None, seams=False):
        self.name = name; self.tex = tex; self.seams = seams; self.chart = CHART.get(name.split('/')[0]) if CHART else None
        self.P, self.UV, self.posed = P, UV, posed            # posed: (S, n, 3) GLB vertices
        key = np.concatenate([P, J, Wt], 1)
        _, topo, = np.unique(key, axis=0, return_inverse=True)[:2]
        self.topo = topo.reshape(-1)
        nt = self.topo.max() + 1
        TF = self.topo[T]
        degenerate = (TF[:, 0] == TF[:, 1]) | (TF[:, 1] == TF[:, 2]) | (TF[:, 0] == TF[:, 2])
        assert not degenerate.any()
        self.T = T[~degenerate].copy(); self.TF = TF[~degenerate].copy(); self.keep_face = keep_face[~degenerate]
        self.nt = nt
        # representative GLB vertex per topological vertex (positions/poses identical within a class)
        rep = np.zeros(nt, np.int64); rep[self.topo] = np.arange(len(P)); self.rep = rep
        self.X = P[rep]; self.XS = posed[:, rep]                                  # (nt,3), (S,nt,3)
        locked = np.zeros(nt, bool)
        edges = {}
        for f, t in enumerate(self.TF):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                edges.setdefault((min(a, b), max(a, b)), []).append(f)
        for (a, b), fs in edges.items():
            if len(fs) != 2:
                locked[a] = locked[b] = True
        glbs = [set() for _ in range(nt)]
        for t, g in zip(self.TF.reshape(-1), self.T.reshape(-1)):
            glbs[t].add(int(g))
        self.seam = np.array([len(x) > 1 for x in glbs])
        for v in range(nt):
            if len(glbs[v]) > (2 if seams else 1):
                locked[v] = True
        locked[np.unique(self.TF[self.keep_face])] = True
        if lockv is not None:                                    # GLB vertices to lock (lined-region border)
            locked[self.topo[lockv]] = True
        self.locked = locked
        self.alive = np.ones(len(self.TF), bool)
        self.vfaces = [set() for _ in range(nt)]
        for f, t in enumerate(self.TF):
            for v in t:
                self.vfaces[v].add(f)
        self.free0 = int((~self.keep_face).sum())
        self._quadrics()
        if self.tex is not None:
            self._tex_reference()

    def _quadrics(self):
        TF = self.TF
        S = self.XS.shape[0]
        n = tri_normals(self.XS, TF)                                              # (S,f,3)
        A = np.linalg.norm(n, axis=-1, keepdims=True) / 2
        nu = n / np.maximum(2 * A, 1e-20)
        d = -(nu * self.XS[:, TF[:, 0]]).sum(-1, keepdims=True)
        p = np.concatenate([nu, d], -1)                                           # (S,f,4)
        K = A[..., None] * p[..., :, None] * p[..., None, :]                       # (S,f,4,4)
        Q = np.zeros((S, self.nt, 4, 4))
        for k in range(3):
            np.add.at(Q, (slice(None), TF[:, k]), K)
        self.Q = Q
        # 5-D rest quadric (position + UV scaled to metres), Garland-Heckbert 1998
        X = self.X; G = self.T
        a3 = np.linalg.norm(np.cross(X[TF[:, 1]] - X[TF[:, 0]], X[TF[:, 2]] - X[TF[:, 0]]), axis=1).sum()
        U = self.UV
        auv = np.abs(cross2(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]])).sum()
        self.s = np.sqrt(a3 / max(auv, 1e-20))
        Q5 = np.zeros((self.nt, 6, 6))
        for f in range(len(TF)):
            pts = [np.concatenate([X[TF[f, k]], self.s * U[G[f, k]]]) for k in range(3)]
            Q5[TF[f]] += self._q5(pts)
        self.Q5 = Q5

    @staticmethod
    def _q5(pts):
        p0, p1, p2 = pts
        e1 = p1 - p0; l1 = np.linalg.norm(e1)
        area = np.linalg.norm(np.cross(pts[1][:3] - p0[:3], pts[2][:3] - p0[:3])) / 2
        if l1 < 1e-12:
            return np.zeros((6, 6))
        e1 /= l1
        e2 = p2 - p0 - np.dot(e1, p2 - p0) * e1; l2 = np.linalg.norm(e2)
        if l2 < 1e-12:
            return np.zeros((6, 6))
        e2 /= l2
        A = np.eye(5) - np.outer(e1, e1) - np.outer(e2, e2)
        b = np.dot(p0, e1) * e1 + np.dot(p0, e2) * e2 - p0
        c = np.dot(p0, p0) - np.dot(p0, e1) ** 2 - np.dot(p0, e2) ** 2
        M = np.zeros((6, 6)); M[:5, :5] = A; M[:5, 5] = b; M[5, :5] = b; M[5, 5] = c
        return area * M

    def _colour(self, uv):
        """per tier RGB (blurred base colour) at glTF UVs (origin top left), shape (tiers, n, 3)"""
        out = []
        for im in self.tex:
            H, W = im.shape[:2]
            x = np.clip((uv[:, 0] % 1) * W, 0, W - 1).astype(int); y = np.clip((uv[:, 1] % 1) * H, 0, H - 1).astype(int)
            out.append(im[y, x])
        return np.stack(out)

    def _tex_reference(self):
        """Store rest samples about 2.5 mm apart to compare local colour in every palette."""
        X, T, U = self.X, self.TF, self.UV
        pts, nrm, col = [], [], []
        for f in range(len(T)):
            a, b, c = X[T[f]]; g = self.T[f]
            n = np.cross(b - a, c - a); A = np.linalg.norm(n) / 2
            if A < 1e-12:
                continue
            k = int(np.clip(np.sqrt(A) / 0.0025, 1, 12))
            i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); m = i + j <= k
            w = np.stack([i[m], j[m], k - i[m] - j[m]], 1) / k
            pts.append(w @ X[T[f]]); col.append(self._colour(w @ U[g])); nrm.append(np.repeat(n[None] / (2 * A), len(w), 0))
        self.ref_p = np.concatenate(pts); self.ref_n = np.concatenate(nrm); self.ref_c = np.concatenate(col, 1)
        self.ref_tree = cKDTree(self.ref_p)

    def tex_ok(self, Tm, Gm):
        X, U = self.X, self.UV
        B = TEX_BARY
        pos = np.einsum('sk,fkc->fsc', B, X[Tm]).reshape(-1, 3); uv = np.einsum('sk,fkc->fsc', B, U[Gm]).reshape(-1, 2)
        n = np.cross(X[Tm[:, 1]] - X[Tm[:, 0]], X[Tm[:, 2]] - X[Tm[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
        n = np.repeat(n, len(B), 0)
        d, idx = self.ref_tree.query(pos, 6)
        ok = (self.ref_n[idx] * n[:, None]).sum(-1) > 0.5
        best = idx[np.arange(len(idx)), np.where(ok, d, np.inf).argmin(1)]
        diff = np.abs(self._colour(uv) - self.ref_c[:, best]).mean(-1).max(0)      # worst tier per sample
        return diff.max() <= TEX_MAX and diff.mean() <= TEX_MEAN

    def chart_ok(self, uv):
        R = self.chart.shape[0]
        s = CHART_W @ uv
        x = np.clip((s[:, 0] * R).astype(int), 0, R - 1); y = np.clip((s[:, 1] * R).astype(int), 0, R - 1)
        return bool(self.chart[y, x].all())

    def neighbours(self, u):
        return {int(v) for f in self.vfaces[u] for v in self.TF[f] if v != u}

    def glb_at(self, f, v):
        k = int(np.flatnonzero(self.TF[f] == v)[0]); return int(self.T[f, k])

    def candidate(self, u, v, check=False):
        """cost of collapsing u onto v, or None when the collapse is not allowed"""
        fu = self.vfaces[u]; fv = self.vfaces[v]
        edge = fu & fv
        if len(edge) != 2:
            return None
        opp = {int(w) for f in edge for w in self.TF[f] if w != u and w != v}
        if self.neighbours(u) & self.neighbours(v) != opp:
            return None
        # A seam can slide only when both incident charts agree on the corner mapping.
        mp = {}
        for f in edge:
            a, b_ = self.glb_at(f, u), self.glb_at(f, v)
            if mp.get(a, b_) != b_:
                return None
            mp[a] = b_
        if len(set(mp.values())) != len(mp):
            return None
        moved = [f for f in fu if f not in edge]
        if not moved:
            return None
        if any(self.glb_at(f, u) not in mp for f in moved):
            return None
        if len(mp) > 1 and not (self.seam[u] and self.seam[v]):
            return None
        gv = next(iter(mp.values()))
        if not check:
            XS, X = self.XS, self.X
            h = np.concatenate([XS[:, v], np.ones((XS.shape[0], 1))], 1)
            e = np.einsum('si,sij,sj->s', h, self.Q[:, u], h)
            cost = float(e.mean() + MAXW * e.max())       # a collapse bad in one pose (an elbow at 115 deg) is not averaged away
            if len(mp) == 1:
                h5 = np.concatenate([X[v], self.s * self.UV[gv], [1.0]])
                cost += W5 * float(h5 @ self.Q5[u] @ h5)
            else:   # seam slide: each face round u against its own chart's 5-D plane (the summed quadric mixes both charts)
                for f in fu:
                    g = self.T[f]; pts = [np.concatenate([X[self.TF[f, k]], self.s * self.UV[g[k]]]) for k in range(3)]
                    h5 = np.concatenate([X[v], self.s * self.UV[mp[self.glb_at(f, u)]], [1.0]])
                    cost += W5 * float(h5 @ self._q5(pts) @ h5)
            return max(cost, 0.0), mp
        Tm = self.TF[moved].copy(); Tm[Tm == u] = v
        Gm = self.T[moved].copy()
        for i, f in enumerate(moved):
            k = int(np.flatnonzero(self.TF[f] == u)[0]); Gm[i, k] = mp[int(self.T[f, k])]
        # rest normal, quality and UV orientation
        X = self.X
        for f, t, g in zip(moved, Tm, Gm):
            old = self.TF[f]
            n0 = np.cross(X[old[1]] - X[old[0]], X[old[2]] - X[old[0]])
            n1 = np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]])
            l0, l1 = np.linalg.norm(n0), np.linalg.norm(n1)
            if l1 < 1e-12 or np.dot(n0, n1) < 0.5 * l0 * l1:
                return None
            if quality(X[t]) < min(0.2, quality(X[old])):
                return None
            U = self.UV; go = self.T[f]
            a0 = cross2(U[go[1]] - U[go[0]], U[go[2]] - U[go[0]]); a1 = cross2(U[g[1]] - U[g[0]], U[g[2]] - U[g[0]])
            if a0 * a1 <= 0 or abs(a1) < 1e-12:
                return None
            # A matching colour alone can hide a triangle sampling the gutter.
            if self.chart is not None and not self.chart_ok(U[g]):
                return None
        # every pose: no flip
        XS = self.XS
        old = self.TF[moved]
        n0 = np.cross(XS[:, old[:, 1]] - XS[:, old[:, 0]], XS[:, old[:, 2]] - XS[:, old[:, 0]])
        n1 = np.cross(XS[:, Tm[:, 1]] - XS[:, Tm[:, 0]], XS[:, Tm[:, 2]] - XS[:, Tm[:, 0]])
        l0 = np.linalg.norm(n0, axis=-1); l1 = np.linalg.norm(n1, axis=-1)
        ok = (n0 * n1).sum(-1) >= 0.2 * l0 * l1
        if not np.all(ok | (l0 < 1e-10)):
            return None
        if deviation(XS[:,u], XS[:,Tm]) > self.limit:
            return None
        if self.tex is not None and not self.tex_ok(Tm, Gm):
            return None
        return mp

    def ladder(self, ratios):
        # Validate expensive changes only at the front of the queue.
        heap = []
        version = np.zeros(self.nt, int)

        def push(u):
            version[u] += 1
            if self.locked[u]:
                return
            for v in self.neighbours(u):
                proposal = self.candidate(u, v)
                if proposal:
                    heapq.heappush(heap, (proposal[0], int(u), int(v), int(version[u])))

        for u in range(self.nt):
            push(u)
        count = self.free0
        for ratio in ratios:
            while count > round(self.free0 * ratio) and heap:
                cost, u, v, gen = heapq.heappop(heap)
                if gen != version[u] or not self.vfaces[u]:
                    continue
                mp = self.candidate(u, v, True)
                if not mp:
                    continue
                ring = self.neighbours(u)
                fu = self.vfaces[u]
                edge = fu & self.vfaces[v]
                for f in edge:
                    self.alive[f] = False
                    for w in self.TF[f]:
                        self.vfaces[w].discard(f)
                    count -= 1
                for f in fu - edge:
                    k = int(np.flatnonzero(self.TF[f] == u)[0])
                    self.TF[f, k] = v
                    self.T[f, k] = mp[int(self.T[f, k])]
                    self.vfaces[v].add(f)
                fu.clear()
                self.Q[:, v] += self.Q[:, u]
                self.Q5[v] += self.Q5[u]
                for w in ring:
                    push(w)
            print(self.name, ratio, self.free0, '->', count, flush=True)
            yield self.T[self.alive], np.flatnonzero(self.alive)
