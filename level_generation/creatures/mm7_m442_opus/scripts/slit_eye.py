"""Which faces show as slits in a posed sleeve from outside: slit_eye.py <clip> <frame>. A visible lining or back face whose neighbours in the picture on both sides (up to 6 mm) are outer cloth."""
import bpy, sys, numpy as np; from pathlib import Path; from mathutils import Vector; from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / __import__('os').environ.get('RIG', 'work/rig.npz')); c = np.load(P / 'work/clips.npz'); V, W, F, part = g['v'], g['w'], g['f'], g['part']; PT = [str(x) for x in g['parts']]
for k, f in zip(a[::2], map(int, a[1::2])):
    R, p = c[k + '|R'][f], c[k + '|p'][f]; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; T = BVHTree.FromPolygons(X.tolist(), F.tolist())
    for s in ('Sleeve.L', 'Sleeve.R'):
        i0 = np.nonzero(part == PT.index(s))[0].min(); q = X[part == PT.index(s)]; C = Vector(q.mean(0)); k_ = 1 if s[-1] == 'L' else -1; tot = {}
        for yaw, el in ((90, 0), (60, 10), (120, 10), (90, 45), (150, 10)):
            y, e = np.radians(yaw), np.radians(el); d = -Vector((np.sin(y) * np.cos(e) * k_, -np.cos(y) * np.cos(e), np.sin(e))); r = d.cross(Vector((0, 0, 1))).normalized(); u = r.cross(d); n = 230; st = .002; G = {}
            for i in range(n):
                for j in range(n):
                    o0 = C + r * (i - n / 2) * st + u * (j - n / 2) * st - d; h = T.ray_cast(o0, d); w = '.'; z_ = 0
                    while h[0] is not None and h[1].dot(d) >= 0 and z_ < 12: z_ += 1; h = T.ray_cast(h[0] + d * 2e-5, d)      # backs are not drawn: the eye looks through them
                    if h[0] is not None and PT[part[F[h[2]][0]]] != s: w = 'x' if z_ else '.'      # another part seen through the sleeve
                    if h[0] is not None and PT[part[F[h[2]][0]]] == s: m = max(F[h[2]]) - i0; w = 'o' if m < 285 else 'x'
                    G[i, j] = (w, h[2])
            for i in range(3, n - 3):
                for j in range(3, n - 3):
                    if G[i, j][0] == 'x' and any(any(G[i + x * z, j + y_ * z][0] == 'o' for z in (1, 2, 3)) and any(G[i - x * z, j - y_ * z][0] == 'o' for z in (1, 2, 3)) for x, y_ in ((1, 0), (0, 1))): tot.setdefault(G[i, j][1], []).append(yaw + el / 100)
        nb = sum(1 for i in range(3, n - 3) for j in range(3, n - 3) if G[i, j][0] == 'b')
        print('EYE', k, f, s, sum(map(len, tot.values())), 'backs in the last view', nb)
        for t_, x in sorted(tot.items(), key=lambda q: -len(q[1]))[:7]: print('EYE   ', PT[part[F[t_][0]]], (F[t_] - i0).tolist(), len(x), sorted(set(x)), V[F[t_]].mean(0).round(3))
