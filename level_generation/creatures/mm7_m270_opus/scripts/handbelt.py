"""Right and left hand against belt, buckle and mail (panel round 3, point 19): for every frame the least distance of the hand's surface (its triangles sampled every 2 mm, not only its points) to the outside of belt and mail; below 0 it is inside. handbelt.py [clip ...] [state=folder]"""
import sys; from pathlib import Path; import numpy as np
A = [x for x in sys.argv[1:] if '=' not in x]; kw = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); P = Path(__file__).resolve().parents[1]; D = Path(kw['state']) if 'state' in kw else P / 'work'; g = np.load(D / 'rig.npz', allow_pickle=True); c = np.load(D / 'clips.npz'); PN = np.array([str(x) for x in g['parts']]); V, W, F, BR, Bp = g['v'], g['w'], g['f'], g['R'], g['pos']; fp = PN[g['part'][F[:, 0]]]
def skin(cl, f): R, p = c[cl + '|R'][f], c[cl + '|p'][f]; B = R @ BR.transpose(0, 2, 1); T = p - np.einsum('jab,jb->ja', B, Bp); return np.einsum('vj,jab,vb->va', W, B, V, optimize=True) + W @ T
def near(q, t):
    """signed distance of points q to triangles t (negative behind the nearest face); only the 14 triangles nearest by sample points are tried"""
    from scipy.spatial import cKDTree
    sm = np.einsum('kb,tbi->tki', B_, t); ids = np.repeat(np.arange(len(t)), len(B_)); K = cKDTree(sm.reshape(-1, 3)).query(q, k=14)[1]; K = ids[K]; a, b, d = t[K, 0], t[K, 1], t[K, 2]; n = np.cross(b - a, d - a); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; Q = q[:, None]; h = ((Q - a) * n).sum(2); pr = Q - h[..., None] * n; ins = np.ones(h.shape, bool); dist = np.full(h.shape, 1e9)
    for x, y in ((a, b), (b, d), (d, a)): ins &= (np.cross(n, y - x) * (pr - x)).sum(2) >= 0; u = np.clip(((Q - x) * (y - x)).sum(2) / (((y - x) ** 2).sum(2) + 1e-15), 0, 1); dist = np.minimum(dist, np.linalg.norm(Q - x - u[..., None] * (y - x), axis=2))
    dist = np.where(ins, np.abs(h), dist); k = dist.argmin(1); r = np.arange(len(q)); return dist[r, k] * np.where(h[r, k] < 0, -1, 1), K[r, k]
S_ = [(i, j) for i in range(6) for j in range(6 - i)]; B_ = np.array([(i / 5, j / 5, 1 - (i + j) / 5) for i, j in S_])
if __name__ == '__main__':
    worst = 9.; belt = np.isin(fp, ['Belt', 'Knot.disc', 'Knot.lace', 'Skirt']); nb = fp[belt]
    for cl in A or ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget'):
        for sd in 'RL':
            h = np.array([x.startswith('Hand') and x.endswith('.' + sd) for x in fp]); o = []
            for f in range(len(c[cl + '|R'])):
                X = skin(cl, f); q = np.einsum('kb,tbi->tki', B_, X[F[h]]).reshape(-1, 3); t = X[F[belt]]; lo, hi = t.min((0, 1)) - .03, t.max((0, 1)) + .03; m = ((q > lo) & (q < hi)).all(1)
                if not m.any(): continue
                d, k = near(q[m], t); m2 = d > -.04; i = np.where(m2, d, 9).argmin(); o.append((round(float(d[i]) * 1000, 1), f, str(nb[k[i]]), str(np.repeat(fp[h], len(B_))[m][i])))
            if o: worst = min(worst, min(o)[0]); print(f'{cl:9s}{sd} nearest mm', min(o), ' under 3 mm:', [x[:2] for x in sorted(o, key=lambda x: x[1]) if x[0] < 3][:12])
    print('HANDBELT', 'PASSED' if worst > 0 else f'FAILED {worst} mm')
