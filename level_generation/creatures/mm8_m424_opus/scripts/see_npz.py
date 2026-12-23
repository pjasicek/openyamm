"""Holes as the game shows them, before there is a GLB: work/rig.npz with work/clips.npz (the test itself is mm8_m412_opus/scripts/see_through.py).
Rays from 14 directions, 3 frames of every clip: a ray that meets a back face first and then no front face within 25 mm looks through the model.
blender -b -P see_npz.py -- [clip ...]"""
import sys, math, numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; r = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); PT = [str(x) for x in r['parts']]
keep = r['part'][r['f'][:, 0]] != PT.index('Dagger'); F = r['f'][keep]; fp = r['part'][F[:, 0]]; V, W, BR, pos = r['v'], r['w'], r['R'], r['pos']; g = [(q, e) for e in (-25, 15) for q in range(0, 360, 60)] + [(0, -60), (0, 60)]; STEP = .014
clips = a or sorted({k.split('|')[0] for k in c.files} - {'Dead'}); tot = {}; rays = 0; PTS = []
for n in clips:
    R, p = c[n + '|R'], c[n + '|p']
    for f in {0, (len(R) - 1) // 4, (len(R) - 1) // 2, len(R) - 1 if n == 'Death' else 0}:
        A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, pos); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
        for az, el in g:
            z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); u = np.cross(D, [0, 0, 1]); u /= np.linalg.norm(u); w = np.cross(u, D); U, Q = X @ u, X @ w; s0 = (X @ D).min()
            for x in np.arange(U.min(), U.max(), STEP):
                for y in np.arange(Q.min(), Q.max(), STEP):
                    O = u * x + w * y + D * (s0 - .1); h = tr.ray_cast(O, D); rays += 1
                    if h[2] is None or fn[h[2]] @ D <= 0: continue
                    d0 = dist = h[3]; f0 = h[2]; ok = False
                    h = tr.ray_cast(O + D * (dist + 1e-4), D)
                    if h[2] is not None: ok = fn[h[2]] @ D <= 0 and h[3] < .025
                    if not ok: PTS.append((fp[f0], V[F[f0]].mean(0), (clips.index(n), f, az, el))); q = tot.setdefault(PT[fp[f0]], [0, {}, [], {}]); q[0] += 1; q[1][n] = q[1].get(n, 0) + 1; q[2].append(V[F[f0]].mean(0)); q[3][(az, el)] = q[3].get((az, el), 0) + 1
np.savez(P / 'work/see_pts.npz', part=np.array([x[0] for x in PTS]), p=np.array([x[1] for x in PTS]), v=np.array([x[2] for x in PTS]), parts=np.array(PT))
print('SEE rays', rays, 'holes', sum(q[0] for q in tot.values()))
for k, q in sorted(tot.items(), key=lambda x: -x[1][0]): m = np.array(q[2]); print(f'SEE {k:12s} {q[0]:4d} at {np.median(m, 0).round(2)} spread {m.std(0).round(2)}', dict(sorted(q[1].items(), key=lambda x: -x[1])[:4]), 'from', dict(sorted(q[3].items(), key=lambda x: -x[1])[:3]))
