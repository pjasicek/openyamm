"""coverage.py [glb]: scripts/coverage.py for a mesh with torn cloth (open edges, so no test for a closed surface). Every second frame of every clip, 14 views, 14 mm grid: a pixel is bad where the first surface of any side lies more than 1 mm
in front of every front face, i.e. where the player looks at a back face or through it."""
from strip import *
from scipy.spatial.transform import Rotation
from tx import raster, Tree
g = G('', sys.argv[1] if len(sys.argv) > 1 else P / 'export/mm7_m438.glb'); N = 242; F = B['f'].astype(int); pt = B['part']; V_ = [Rotation.from_euler('ZX', [a, e], degrees=True).as_matrix()[:, [0, 2, 1]] for e in (-25, 15) for a in range(0, 360, 60)] + [Rotation.from_euler('ZX', [0, e], degrees=True).as_matrix()[:, [0, 2, 1]] for e in (-60, 60)]; tot = [0, 0]; reg = {}
for an in g.j['animations']:
    if an['name'] in ('Walking', 'Running'): continue
    t, M, _ = mats(g, an['name']); hit = bad = 0; worst = (0, 0)
    for k in range(0, len(t), 2):
        A = np.einsum('ij,jkl->ikl', WD2, M[k]); v = (np.einsum('ikl,il->ik', A[:, :3, :3], BV) + A[:, :3, 3]) / 1000; v = v - (v.max(0) + v.min(0)) / 2; fb = 0
        for R in V_:
            q = v @ R; p = np.c_[q[:, 0] / .014 + N / 2, -q[:, 1] / .014 + N / 2, q[:, 2] + 32]; i0, _, z0 = raster(p, F, N, False); i1, _, z1 = raster(p, F, N, True); h = z1 > 0; b = h & (z0 < z1 / (1 + .025 * z1)); hit += h.sum()
            if b.any():
                e = q[F[:, 1:]] - q[F[:, :1]]; fr = np.cross(e[:, 0], e[:, 1])[:, 2] > 0; y, x = np.nonzero(b); pts = np.c_[(x + .5 - N / 2) * .014, (N / 2 - y - .5) * .014, 1 / z1[b] - 32]; d = Tree(q, F[fr]).near(pts, .03)[0]; m = d > .001; fb += m.sum()
                for w in pt[F[i1[y[m], x[m]], 0]]: reg[w] = reg.get(w, 0) + 1
        bad += fb; worst = max(worst, (int(fb), k))
    tot[0] += hit; tot[1] += bad; print(f"{an['name']:9s} pixels {hit:8d}  back face seen {bad:5d} ({100 * bad / hit:.3f} %)  worst frame {worst[1]} with {worst[0]} in 14 views", flush=True)
print('all', tot, f'{100 * tot[1] / tot[0]:.3f} %', dict(sorted(reg.items(), key=lambda q: -q[1])))
