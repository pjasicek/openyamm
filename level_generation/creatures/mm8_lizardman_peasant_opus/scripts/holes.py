"""Holes as the game shows them (front faces only), on the baked clips: the ray test of mm8_m412_opus/scripts/see_through.py, before there is a GLB. blender -b -P holes.py -- [clip ...]"""
import bpy, sys, math, numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); mc = np.load(P / 'work/mesh_clips.npz'); F = g['f']; PT = [str(x) for x in g['parts']]; part = g['part']; V = g['v']; a = sys.argv[sys.argv.index('--') + 1:]; dirs = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]; tot = {}; rays = 0
CL = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; par = g['parent']; under = lambda j, r: j == r or (par[j] >= 0 and under(par[j], r)); nk, hd = N.index('B_Neck'), N.index('B_Head')
def look(yaw, pitch):                                      # the head turned as the game does it: neck and head share the turn
    R, p = CL['Standing|R'][0].copy(), CL['Standing|p'][0].copy(); cz, sz, cx, sx = *(f(math.radians(yaw / 2)) for f in (math.cos, math.sin)), *(f(math.radians(-pitch / 2)) for f in (math.cos, math.sin)); B = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    for j0 in (nk, hd):
        js = [j for j in range(len(N)) if under(j, j0)]; o = p[j0].copy(); R[js] = B @ R[js]; p[js] = (p[js] - o) @ B.T + o
    return np.einsum('vj,jab,vb->va', g['w'], R, V, optimize=True) + g['w'] @ (p - np.einsum('jab,jb->ja', R, g['pos']))
mc = {k: mc[k] for k in mc.files}; mc['Look'] = np.array([look(y, q) for y, q in ((60, 0), (-60, 0), (0, 35), (0, -35), (60, 35), (-60, 35), (60, -35), (-60, -35))])
for k in a or [x for x in mc if x not in ('f', 'col', 'pal')]:
    n = len(mc[k]); 
    for fr in range(8) if k == 'Look' else sorted({0, n // 4, n // 2, 3 * n // 4, n - 1} | ({11, 13} if k == 'Attack' else set())):
        X = mc[k][fr].astype(float); tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
        for az, el in dirs:
            z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); u = np.cross(D, [0, 0, 1]); u /= np.linalg.norm(u); w = np.cross(u, D); U, Q, s0 = X @ u, X @ w, (X @ D).min() - .1
            for x in np.arange(U.min(), U.max(), .014):
                for y in np.arange(Q.min(), Q.max(), .014):
                    O = u * x + w * y + D * s0; h = tr.ray_cast(O, D); rays += 1
                    if h[2] is None or fn[h[2]] @ D <= 0: continue
                    d0 = dist = h[3]; f0 = h[2]; ok = False
                    for _ in range(8):
                        h = tr.ray_cast(O + D * (dist + 1e-4), D)
                        if h[2] is None: break
                        dist += h[3] + 1e-4
                        if fn[h[2]] @ D <= 0: ok = dist - d0 < .025; break
                    if not ok: r = tot.setdefault(PT[part[F[f0, 0]]], [0, {}, [], {}]); r[0] += 1; r[1][k] = r[1].get(k, 0) + 1; r[2].append(V[F[f0]].mean(0)); r[3][(az, el)] = r[3].get((az, el), 0) + 1
print('HOLES rays', rays, 'holes', sum(r[0] for r in tot.values()))
for k, r in sorted(tot.items(), key=lambda x: -x[1][0]): q = np.array(r[2]); print(f'   {k:14s} {r[0]:5d} at {np.median(q, 0).round(2)} spread {q.std(0).round(2)}', dict(sorted(r[1].items(), key=lambda x: -x[1])[:4]), 'from', dict(sorted(r[3].items(), key=lambda x: -x[1])[:4]))
