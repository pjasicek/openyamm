"""Holes as the game shows them (front faces only), on the npz model: after mm8_m412_opus/scripts/see_through.py. A ray that meets a back face first
and then no front face within 25 mm looks through the model. see.py [clip ...]"""
import sys, math, numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; DBG = [x[6:] for x in a if x.startswith('debug=')]; a = [x for x in a if 'debug=' not in x]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); PT = np.array([str(x) for x in g['parts']]); V, W, F = g['v'], g['w'], g['f']; fp = PT[g['part']][F[:, 0]]; G = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]; STEP = .014; tot = {}; rays = 0
for k in a or sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; n = len(R)
    for f in (np.linspace(0, n - 1, 6 if a else 3).round().astype(int)):
        A = R[f] @ g['R'].transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, g['pos']); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
        for az, el in G:
            z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); u = np.cross(D, [0, 0, 1]); u /= np.linalg.norm(u); w = np.cross(u, D); U, Q = X @ u, X @ w; s0 = (X @ D).min() - .1
            for x in np.arange(U.min(), U.max(), STEP):
                for y in np.arange(Q.min(), Q.max(), STEP):
                    O = u * x + w * y + D * s0; h = tr.ray_cast(O, D); rays += 1
                    if h[2] is None or fn[h[2]] @ D <= 0: continue
                    d0 = dist = h[3]; f0 = h[2]; ok = False; seq = [(str(fp[f0]), 'back', 0)]
                    for _ in range(8):
                        h = tr.ray_cast(O + D * (dist + 1e-4), D)
                        if h[2] is None: break
                        dist += h[3] + 1e-4; seq.append((str(fp[h[2]]), 'front' if fn[h[2]] @ D <= 0 else 'back', round((dist - d0) * 1000)))
                        if fn[h[2]] @ D <= 0: ok = dist - d0 < .025; break
                    if not ok and str(fp[f0]) in DBG and np.random.rand() < .1: print('DBG', k, f, (az, el), 'at', (O + D * d0).round(3).tolist(), seq)
                    if not ok: r = tot.setdefault(str(fp[f0]) + (' lying' if k in ('Death', 'Dead') else ''), [0, {}, {}, []]); r[0] += 1; r[1][k] = r[1].get(k, 0) + 1; r[2][(az, el)] = r[2].get((az, el), 0) + 1; r[3].append(V[F[f0]].mean(0))
print('SEE rays', rays, 'standing clips', sum(r[0] for q, r in tot.items() if 'lying' not in q), 'holes', sum(r[0] for r in tot.values()))
for k, r in sorted(tot.items(), key=lambda x: -x[1][0]): print(f'SEE {k:22s}{r[0]:5d} at rest {np.median(r[3], 0).round(2)}', dict(sorted(r[1].items(), key=lambda x: -x[1])[:4]), 'from', dict(sorted(r[2].items(), key=lambda x: -x[1])[:3]))
