"""uvpart.py: names the part of every triangle of a level that shares LOD0's UVs: the UV centre lies in one triangle of LOD0 (nearest in space where charts are close)."""
import sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as G
def parts(g0, mesh0, g, mesh, npz):
    pn = np.load(npz); P0, F0, _, _, o0 = g0.geo(mesh0); U0 = np.concatenate([g0.acc(p['attributes']['TEXCOORD_0']) for p in mesh0['primitives']]).astype(float); C0 = P0[F0].mean(1); d, i = cKDTree(pn['centre']).query(C0); assert d.max() < 1e-3, d.max(); nm = pn['name'][i].astype(str)
    P, F, _, _, o = g.geo(mesh); U = np.concatenate([g.acc(p['attributes']['TEXCOORD_0']) for p in mesh['primitives']]).astype(float); c = U[F].mean(1); X = P[F].mean(1); out = []; near = []
    for f in range(len(F)):
        t = U0[F0]; m = np.flatnonzero((o0[:, 0] == o[f, 0]) & (t[:, :, 0].min(1) <= c[f, 0]) & (t[:, :, 0].max(1) >= c[f, 0]) & (t[:, :, 1].min(1) <= c[f, 1]) & (t[:, :, 1].max(1) >= c[f, 1])); a, b, e = t[m, 0], t[m, 1], t[m, 2]; D = (b[:, 0]-a[:, 0])*(e[:, 1]-a[:, 1])-(e[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); D = np.where(abs(D) < 1e-14, 1e-14, D); q = c[f] - a
        v = (q[:, 0]*(e[:, 1]-a[:, 1])-(e[:, 0]-a[:, 0])*q[:, 1])/D; w = ((b[:, 0]-a[:, 0])*q[:, 1]-q[:, 0]*(b[:, 1]-a[:, 1]))/D; k = m[(v > -1e-6) & (w > -1e-6) & (v + w < 1 + 1e-6)]
        if not len(k): k = np.flatnonzero(o0[:, 0] == o[f, 0]); k = k[[np.argmin(((U0[F0[k]].mean(1) - c[f]) ** 2).sum(1))]]
        j = k[np.argmin(((C0[k] - X[f]) ** 2).sum(1))]; out.append(nm[j]); near.append(np.linalg.norm(C0[j] - X[f]))
    return np.array(out), np.array(near), P, F, o
if __name__ == '__main__':
    from collections import Counter
    b = G.Glb(sys.argv[1]); npz = sys.argv[4]
    n, d, P, F, o = parts(b, b.lod(0), b, b.lod(0), npz); T = lambda k: {tuple(x) for x in np.round(P[F[np.isin(n, k)]].reshape(-1, 3), 5)}; h, r = T(['Hair']), T(['Head', 'Head.unseen', 'Head.face']); print('LOD0 points hair', len(h), 'head', len(r), 'shared', len(h & r))
    for f in sys.argv[2:4]:
        g = G.Glb(f); n, d, P, F, o = parts(b, b.lod(0), g, g.lod(1), npz); key = np.sort(np.unique(np.round(P, 6), axis=0, return_inverse=True)[1].ravel()[F], 1); _, i, c = np.unique(key, axis=0, return_inverse=True, return_counts=True); print(f, dict(Counter(n)), 'far mm', round(d.max() * 1000, 1), 'turned hair', int(((c[i.ravel()] > 1) & (n == 'Hair')).sum()))
        e = Counter(); K = np.unique(np.round(P, 6), axis=0, return_inverse=True)[1].ravel()[F]
        for t in K[n == 'Hair']:
            for a in range(3): e[tuple(sorted((t[a], t[a-1])))] += 1
        print('  hair border edges', sum(v == 1 for v in e.values()))
