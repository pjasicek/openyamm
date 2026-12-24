"""Which part's inside is seen, and where: rays as in see_through.py on the posed rig. hole_parts.py -- [clip:frame ...]"""
import bpy, sys, math, numpy as np
from pathlib import Path
from collections import Counter, defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:] or ['Standing:0', 'Attack:12', 'Attack:22', 'Fidget:60', 'Dead:0', 'Death:18', 'Hit:7', 'Running:8']; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); PT = [str(x) for x in g['parts']]; part = g['part']; T = g['f']; cnt = Counter(); pl = defaultdict(list)
for s in a:
    k, f = s.split(':'); R, p = c[k + '|R'][int(f)], c[k + '|p'][int(f)]; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); X = np.einsum('vj,jab,vb->va', g['w'], A, g['v'], optimize=True) + g['w'] @ t; B = BVHTree.FromPolygons(X.tolist(), T.tolist()); lo, hi = X.min(0), X.max(0); m = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2
    for az in range(0, 360, 60):
        for el in (-60, -25, 15, 60):
            z, e = math.radians(az), math.radians(el); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); q = d.to_track_quat('Z', 'Y'); x, y = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); n = int(2 * r / .012)
            for i in range(n):
                for j in range(n):
                    o = Vector(m) + x * (-r + i * .012) + y * (-r + j * .012) + d * 3; h = B.ray_cast(o, -d)
                    if h[0] is None or h[1].dot(d) > 0: continue
                    b = h[0]; h2 = B.ray_cast(b - d * 1e-4, -d, .025)
                    if h2[0] is not None and h2[1].dot(d) > 0: continue
                    b0 = B.ray_cast(b + d * .001, -d, .002); fi = h[2]; n_ = PT[part[T[fi][0]]].split('.')[0]; cnt[n_] += 1; pl[n_].append(g['v'][T[fi]].mean(0))
for n, k in cnt.most_common(14): q = np.array(pl[n]); u, w = np.unique(q.round(2) * [0, 0, 1] + np.abs(q).round(1) * [1, 1, 0], axis=0, return_counts=True); print(n, k, [(u[i].round(2).tolist(), int(w[i])) for i in np.argsort(-w)[:5]])
