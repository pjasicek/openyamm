"""UVs for a reduced triangle that never show another material. The shared builder extrapolates a corner beyond its chart when a triangle crosses a UV seam; on this atlas (many small charts at
wrists and ankles beside the feathers) that painted white patches on the skin. Here every candidate is tested against the part map; the last resort shrinks the UV triangle onto its middle."""
import itertools
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; from sets import fam
GROUP = dict(Skin='skin', Head='skin', FinSpine='skin', FinRib='skin', Fin='fin', Fang='ivory', Tooth='ivory', Claw='ivory', Eye='eye', Tunic='cloth', Skirt='cloth', Plug='cloth', PlugSkirt='cloth', Belt='trim', Bind='trim', Cord='trim', Scarf='scarf', Rings='gold', Ruff='feather', Fringe='feather', Gorget='feather', Apron='apron')
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); B_ = np.array([(a / 6, b / 6, 1 - (a + b) / 6) for a in range(7) for b in range(7 - a)]); B_ = B_ * .94 + .02
B7 = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [3, 3, 1], [3, 1, 3], [1, 3, 3]], float); B7 /= B7.sum(1)[:, None]
class Safe:
    def __init__(self, positions, faces, uv, island, island_faces):
        self.p, self.f, self.uv, self.isl, self.iff = positions, faces, uv, island, island_faces; self.cen = positions[faces].mean(1); self.tree = cKDTree(self.cen); q = positions[faces]; self.fn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); self.fn /= np.maximum(np.linalg.norm(self.fn, axis=1)[:, None], 1e-12); best = None
        for w in ('Head', 'Body'):
            q = np.load(P / f'work/geo_{w}.npz'); t = cKDTree(q['v'][q['f']].mean(1) @ C.T); d, i = t.query(self.cen)
            if best is None or np.median(d) < best[0]: best = (np.median(d), w, np.array([GROUP[fam(names[k])] for k in q['part'][q['f'][:, 0]]])[i])
        self.w, self.g = best[1], best[2]; part = np.load(P / f'work/raster_{self.w}.npz')['part']; lut = np.array([GROUP[fam(n)] for n in names] + ['']); self.map = lut[part]; self.N = part.shape[0]; self.n = dict(own=0, other=0, near=0, shrunk=0, mixed=0)
        # the material of a reduced triangle comes from its corners: the middle of a coarse belt or arm ring lies inside the ring, where the cloth or skin below is nearer than the ring itself
        self.vg = [set() for _ in positions]; [self.vg[v].add(g) for tri, g in zip(faces.tolist(), self.g.tolist()) for v in tri]; self.sub = {g: np.flatnonzero(self.g == g) for g in set(self.g.tolist())}; self.trees = {g: cKDTree(self.cen[i]) for g, i in self.sub.items()}
        from PIL import Image
        self.img = np.asarray(Image.open(P / f"work/maps/tier_{'m400_head' if self.w == 'Head' else 'm400'}_m400_a.png").convert('RGB').resize((512, 512), Image.BOX), float) / 255; mid = self.look(uv[faces].mean(1)); print('tone', {k: mid[self.g == k].mean(0).round(2).tolist() for k in self.sub})
        self.dens = np.median(np.linalg.norm(uv[faces[:, 1]] - uv[faces[:, 0]], axis=1) / np.maximum(np.linalg.norm(positions[faces[:, 1]] - positions[faces[:, 0]], axis=1), 1e-9))
    def bad(self, u, g):
        s = np.clip((B_ @ u * self.N).astype(int), 0, self.N - 1); m = self.map[s[:, 1], s[:, 0]]; return ((m != g) & (m != '')).mean() + .5 * (m == '').mean()
    def clamp(self, x, tri):
        a, b, c = (self.p[self.f[tri, k]] for k in range(3)); e1, e2, d = b - a, c - a, x - a; g11, g12, g22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); h1, h2 = (d * e1).sum(1), (d * e2).sum(1); det = np.maximum(g11 * g22 - g12 ** 2, 1e-20); v = (h1 * g22 - h2 * g12) / det; w = (h2 * g11 - h1 * g12) / det
        bc = np.clip(np.stack([1 - v - w, v, w], 1), 0, None); bc /= bc.sum(1)[:, None]; q = bc[:, :1] * a + bc[:, 1:2] * b + bc[:, 2:] * c; k = np.linalg.norm(q - x, axis=1).argmin(); return bc[k] @ self.uv[self.f[tri[k]]]
    def in_island(self, i, X, cand, nrm, fn):
        opts = []
        for x, c in zip(X, cand):
            s = c[self.isl[c] == i]
            if len(s): m = nrm[s] @ fn; s = s[m > max(m.max() - .6, -2)][:4]; opts.append([(int(v), None) for v in s])
            else: opts.append([(int(c[np.argmax(nrm[c] @ fn)]), self.clamp(x, self.iff[i]))])
        u = lambda o: self.uv[o[0]] if o[1] is None else o[1]; per = lambda o: sum(np.linalg.norm(u(o[a]) - u(o[a - 1])) for a in range(3)); o = min(itertools.product(*opts), key=per); return o, np.array([u(q) for q in o]), per(o)
    def look(self, u): s = np.clip((u * len(self.img)).astype(int), 0, len(self.img) - 1); return self.img[s[:, 1], s[:, 0]]
    def truth(self, X, g, fn):
        """Colours of the full mesh under seven points of the reduced triangle, from the nearest faces of the same material that look the same way."""
        q = B7 @ X; k = min(16, len(self.sub[g])); nn = self.sub[g][self.trees[g].query(q, k=k)[1].reshape(len(q), -1)]; out = []
        for x, c in zip(q, nn): ok = c[self.fn[c] @ fn > .35]; out.append(self.clamp(x, ok if len(ok) else c[:4]))
        return self.look(np.array(out)), nn
    def pick(self, X, cand, nrm, fn):
        sets = [set().union(*(self.vg[v] for v in c)) for c in cand]; both = set.intersection(*sets) or set.union(*sets); self.n['mixed'] += len(set.intersection(*sets)) == 0
        g = min(sorted(both), key=lambda k: self.trees[k].query(X.mean(0))[0]); want, near = self.truth(X, g, fn); plen = sum(np.linalg.norm(X[a] - X[a - 1]) for a in range(3)) * self.dens; votes = {}; ok = near[self.fn[near] @ fn > .2]
        for i in self.isl[self.f[ok.ravel(), 0]].tolist(): votes[i] = votes.get(i, 0) + 1
        for c in cand:
            k = c[nrm[c] @ fn > -.1]
            for i in set(self.isl[k if len(k) else c].tolist()): votes[i] = votes.get(i, 0) + 8
        order = sorted((i for i in votes if (self.g[self.iff[i]] == g).any()), key=lambda i: -votes[i])[:9]; best = None
        for r, i in enumerate(order):
            o, u, p = self.in_island(i, X, cand, nrm, fn); diff = np.abs(self.look(B7 @ u) - want).mean(1) * (g != 'feather');      # feathers overlap: the nearest surface is often another one, their own chart is right
            own = self.iff[i]; c_ = own[np.linalg.norm(self.cen[own] - X.mean(0), axis=1).argmin()]; away = .4 * max(0, .5 - self.fn[c_] @ fn)      # the chart of the other side of a thin leaf
            b = away + 2 * self.bad(u, g) + .15 * max(0, p / max(plen, 1e-9) - 1.8) + diff.mean() * 3 + .5 * max(0, .35 - p / max(plen, 1e-9))
            if best is None or b < best[0] - .02: best = (b, r, o, u, self.bad(u, g), diff.mean())
        if best and best[4] < .12 and best[5] < .10: self.n['own' if best[1] == 0 else 'other'] += 1; return best[2]
        c = [int(q[np.argmax(nrm[q] @ fn)]) for q in cand]; tone = want.mean(0); top = None      # no chart carries the triangle: a small patch of the same material in the right tone
        pool = list(dict.fromkeys(near[:, :6].ravel().tolist())); pool = [q for q in pool if self.fn[q] @ fn > 0] or pool
        for near_ in pool:
            home = self.isl[self.f[near_, 0]]; mid = self.uv[self.f[near_]].mean(0); base = np.array([self.clamp(x, self.iff[home]) for x in X])
            for s in (1, .7, .45, .25, .1):
                u = mid + s * (base - mid); q = 2 * self.bad(u, g) + 3 * np.abs(self.look(B7 @ u).mean(0) - tone).mean() + .1 * (1 - s)
                if top is None or q < top[0]: top = (q, s, u)
        if best and best[4] < .12 and (top is None or best[0] < top[0]): self.n['other'] += 1; return best[2]
        self.n['near' if top[1] == 1 else 'shrunk'] += 1; return [(v, q) for v, q in zip(c, top[2])]
    def report(self): print('UV', self.w, self.n)
