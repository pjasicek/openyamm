"""geomgate.py <before> <new>: per colour level: faces against their own normals, thin faces, open edges; shadow levels: how far they stand out of each colour level they can meet, in the frozen moments (mm)"""
import sys, numpy as np; from pathlib import Path; from scipy.spatial import cKDTree; sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb; sys.path.append(str(Path(__file__).resolve().parents[1])); import fit; from chars import CH
def mesh(g, m, S):
    P, F, o, N = [], [], 0, []
    for p in m['primitives']:
        a = p['attributes']; X = g.acc(a['POSITION']).astype(float); n = g.acc(a['NORMAL']).astype(float) if 'NORMAL' in a else np.zeros_like(X); Y = np.zeros_like(X)
        for k in ('0', '1'):
            if f'JOINTS_{k}' in a: J = g.acc(a[f'JOINTS_{k}']).astype(int); W = g.acc(a[f'WEIGHTS_{k}']).astype(float); Y += np.einsum('vk,vkab,vb->va', W, S[J][:, :, :3], np.c_[X, np.ones(len(X))])
        P.append(Y); N.append(n); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + o); o += len(X)
    return np.concatenate(P), np.concatenate(N), np.concatenate(F)
def out(X, V, F):
    t = V[F]; n = fit.un(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); s = np.concatenate([(t * np.array(b)[None, :, None]).sum(1) for b in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (1, 0, 0), (0, 1, 0), (0, 0, 1))]); i = cKDTree(s).query(X, k=40)[1] % len(F); B, d = fit.closest(X, t[i][:, :, 0], t[i][:, :, 1], t[i][:, :, 2]); j = d.argmin(1); r = np.arange(len(X)); q = (B[r, j][..., None] * t[i[r, j]]).sum(1); sg = ((X - q) * n[i[r, j]]).sum(1); return np.where(sg > 0, d[r, j], 0) * 1000
char = next(c for c in CH if c in sys.argv[2])
for f in sys.argv[1:3]:
    g = Glb(f); M = g.d['meshes']; r = next(m for m in M if 'openyamm_shadow_lods' in m.get('extras', {})); col = [r] + [M[i] for i in r['extras']['openyamm_lods']]; sh = [M[i] for i in r['extras']['openyamm_shadow_lods']]; S = g.pose({})[0]
    for m in col + sh:
        X, N, F = mesh(g, m, S); t = X[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; print(Path(f).parent.name, '%-18s' % m['name'], len(F), 'against own normals', int(((N[F].sum(1) * n).sum(1) <= 0).sum()), 'no area', int((ar < 1e-9).sum()), 'NaN', int(np.isnan(X).sum() + np.isnan(N).sum()))
    for nm, (clip, sec) in CH[char]['moments'].items():
        S = g.pose(g.frame(clip, sec))[0]; C = [mesh(g, m, S) for m in col]; H = [mesh(g, m, S) for m in sh]; w = []
        for s, cs in ((0, (0, 1)), (1, (0, 1, 2)), (2, (1, 2, 3)), (3, (2, 3))):
            for c in cs: o = out(np.unique(H[s][0].round(6), axis=0), C[c][0], C[c][2]); w.append('s%d/c%d %.0f %.0f' % (s, c, np.percentile(o, 95), o.max()))
        print('  stands out p95 max mm', nm, '; '.join(w))
