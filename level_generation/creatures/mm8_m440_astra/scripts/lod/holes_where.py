"""Which parts let you see through: holes_where.py <level> <clip> <frame ...>. Same rays as holes_all.py; the part of the back face that the ray meets, cm2 over 14 directions, with the direction that shows it most."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts/lod')]
from bvh import Tree
from texren import Tex
import data
from holes_dirs import D, ST
lv, clip, fr = int(sys.argv[1]), sys.argv[2], list(map(int, sys.argv[3:])); g = Tex(P / 'export/t/mm8_m440.glb', 'm440_b', level=lv); F = g.b.f; b = data.body(); L = np.load(P / f'work/lod/body_lod{lv}.npz', allow_pickle=True); t, _ = g.g.world(clip); C, W = Counter(), {}
c0 = L['v'][L['f']].mean(1); c1 = g.b.v[F].mean(1); from_ = np.array([np.argmin(((c0 - x) ** 2).sum(1)) for x in c1 * (1000 if abs(c0).max() > 50 else 1)]); print('match worst', np.sqrt(((c0[from_] - c1 * (1000 if abs(c0).max() > 50 else 1)) ** 2).sum(1)).max()); part = b['PT'][L['own'][from_]]
for q in fr:
    V, _ = g.pose(g.at(clip, float(t[q]))); v = V[0]; n = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); k = np.linalg.norm(n, axis=1) > 1e-10; f, n, pt = F[k], n[k], part[k]; T = Tree(v, f); ce = .5 * (v.min(0) + v.max(0))
    for di, d in enumerate(D):
        x = np.cross([0, 1., 0], d); x /= np.linalg.norm(x); y = np.cross(d, x); w = (v - ce) @ np.c_[x, y]; lo, hi = w.min(0), w.max(0); X, Y = np.meshgrid(np.arange(lo[0], hi[0], ST), np.arange(lo[1], hi[1], ST)); o = ce + X.reshape(-1, 1) * x + Y.reshape(-1, 1) * y + d * 2.5; dd = np.tile(-d, (len(o), 1)); t0, h0, _ = T.trace(o, dd, 6., 0); m = h0 >= 0; m[m] = n[h0[m]] @ d < 0
        if not m.any(): continue
        t1, h1, _ = T.trace(o[m], dd[m], 6., 1); bad = (h1 < 0) | (t1 - t0[m] > .025)
        for p, c in Counter(pt[h0[m][bad]]).items(): C[p] += c; W.setdefault(p, Counter())[di] += c
for p, c in C.most_common(12): print(f'{p:12s} {c * ST * ST * 1e4 / len(fr):6.1f} cm2 per frame; directions', W[p].most_common(3))
