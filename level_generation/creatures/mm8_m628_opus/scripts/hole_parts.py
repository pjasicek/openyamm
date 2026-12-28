"""Which part's back faces are seen: rays as in see_through.py against one posed frame of the final body; per part the count and mean place. hole_parts.py <clip> <frame> [step m]"""
import sys, numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/scripts')
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; P = __import__('pathlib').Path(__file__).resolve().parents[1]; G = np.load(P / 'work/final.npz'); c = np.load(P / f'work/fin_{a[0]}.npz'); f = int(a[1]); st = float(a[2]) if len(a) > 2 else .014
W, B, BR, V, F = G['w'], G['pos'], G['R'], G['v'], G['f']; R, p = c['R'][f], c['p'][f]; A = np.einsum('jab,jcb->jac', R, BR); v = np.einsum('vj,jab,vb->va', W, A, V) + W @ (p - np.einsum('jab,jb->ja', A, B)); n = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15
T = BVHTree.FromPolygons(v.tolist(), F.tolist()); PN = [str(x) for x in G['parts']]; cen = (v.min(0) + v.max(0)) / 2; rad = np.linalg.norm(np.ptp(v, 0)) / 2; H = {}; SKY = {}
for az, el in [(q, e) for q in range(0, 360, 60) for e in (-25, 15)] + [(0, 60), (0, -60)]:
    z, e = np.radians(az), np.radians(el); d = -np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); s = np.cross(d, [0, 0, 1]); s /= np.linalg.norm(s); u = np.cross(s, d)
    for i in np.arange(-rad, rad, st):
        for j in np.arange(-rad, rad, st):
            o = Vector(cen + s * i + u * j - d * rad * 1.5); D = Vector(d); h, _, k, t = T.ray_cast(o, D)
            if h is None or n[k] @ d <= 0: continue
            q = h; ok = False
            for _ in range(6):
                q2, _, k2, t2 = T.ray_cast(q + D * 1e-5, D)
                if q2 is None or (q2 - h).length > .025: break
                if n[k2] @ d < 0: ok = True; break
                q = q2
            if ok: continue
            sky = True; q = h
            for _ in range(20):
                q2, _, k2, t2 = T.ray_cast(q + D * 1e-5, D)
                if q2 is None: break
                if n[k2] @ d < 0: sky = False; break
                q = q2
            if sky: SKY[PN[G['part'][k]]] = SKY.get(PN[G['part'][k]], 0) + 1
            x = H.setdefault(PN[G['part'][k]], []); x.append((*(np.array(h) - 0), az, el))
print('HOLE to the sky:', SKY)
for k, x in sorted(H.items(), key=lambda q: -len(q[1])): x = np.array(x); print(f'HOLE {k:18} {len(x):4} at {x[:, :3].mean(0).round(3).tolist()} spread {x[:, :3].std(0).round(3).tolist()} views', {tuple(int(q) for q in w): int(m) for w, m in zip(*np.unique(x[:, 3:], axis=0, return_counts=True))})
