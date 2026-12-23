"""Holes as the game shows them, on work/rig.npz + work/clips.npz before there is a GLB: same rays and same rule as mm8_m412_opus/scripts/see_through.py
with a finer step, because the linings lie 0.4 mm behind the cloth (a ray that meets a BACK face first and then no front face within 25 mm looks through the model). blender -b -P see_npz.py -- [clip ...]"""
import sys, math, numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, F = g['v'], g['w'], g['f']; PT = np.array([str(x) for x in g['parts']])[g['part']][F[:, 0]]
views = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]; STEP = .014; tot = {}; rays = 0
for k in a or sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos'])
    for f in sorted({int((len(R) - 1) * q) for q in (.25, .5, .75)}):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
        for az, el in views:
            z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); u = np.cross(D, [0, 0, 1]); u /= np.linalg.norm(u); w = np.cross(u, D); U, Y = X @ u, X @ w; s0 = (X @ D).min()
            for x in np.arange(U.min(), U.max(), STEP):
                for y in np.arange(Y.min(), Y.max(), STEP):
                    O = u * x + w * y + D * (s0 - .1); h = tr.ray_cast(O, D); rays += 1
                    if h[2] is None or fn[h[2]] @ D <= 0: continue
                    d0 = dist = h[3]; f0 = h[2]; ok = False
                    for _ in range(8):
                        h = tr.ray_cast(O + D * (dist + 2e-6), D)
                        if h[2] is None: break
                        dist += h[3] + 2e-6
                        if h[2] == f0: continue
                        if fn[h[2]] @ D <= 0: ok = dist - d0 < .025; break
                    if not ok: r = tot.setdefault(str(PT[f0]), [0, {}, [], {}]); r[0] += 1; r[1][k] = r[1].get(k, 0) + 1; r[2].append(V[F[f0]].mean(0)); r[3][(az, el)] = r[3].get((az, el), 0) + 1
print('SEE rays', rays, 'holes', sum(r[0] for r in tot.values()))
for k, r in sorted(tot.items(), key=lambda x: -x[1][0]): q = np.array(r[2]); print(f'SEE   {k:14s} {r[0]:5d} rest place {np.median(q, 0).round(2)} spread {q.std(0).round(2)}', dict(sorted(r[1].items(), key=lambda x: -x[1])[:4]), 'from', dict(sorted(r[3].items(), key=lambda x: -x[1])[:4]))
