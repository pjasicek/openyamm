"""fit.py <in.glb> <out.glb> <open.npz or -> <level:max mm> ...: brings a far level back onto LOD0's surface. A collapse puts chords inside the limbs, so sleeves and boots get thinner; here every point moves along its normal,
by least squares over samples of the far faces against the nearest LOD0 surface that looks the same way, at most the given mm. Points whose faces lie where LOD0 is covered (open.npz: share of free sky) stay, so
layers that were set back under a garment do not come out. The floor stays the lowest point. UVs, normals, weights and triangles do not change; turned copies move with their faces, the shadow copy of the level too when it has the same points."""
import sys; from pathlib import Path; import numpy as np; from scipy.sparse import csr_matrix, diags, vstack; from scipy.sparse.linalg import lsqr; from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as G
g = G.Glb(sys.argv[1]); P, F, _, _, _ = g.geo(g.lod(0)); BA = np.array([(a, b, 6 - a - b) for a in range(7) for b in range(7 - a)]) / 6; X = P[F]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
if sys.argv[3] == '-': op = np.ones(len(F))
else: o = np.load(sys.argv[3]); d, i = cKDTree(o['centre'] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T).query(X.mean(1)); op = o['open'][i]; print('open faces', (d < .02).mean().round(3))
S = np.einsum('ba,fax->fbx', BA, X).reshape(-1, 3); SF = np.repeat(np.arange(len(F)), len(BA)); CL = [cKDTree(np.c_[S, n[SF] * .02])]
B2 = np.array([(a, b, 5 - a - b) for a in range(6) for b in range(6 - a)]) / 5
for x in sys.argv[4:]:
    k, cap = x.split(':'); k = int(k); cap = float(cap) / 1000; m = g.lod(k); Q, H, _, _, _ = g.geo(m); U, T = np.unique(np.round(Q, 6), axis=0, return_inverse=True); T = T.ravel(); key = np.sort(T[H], 1); _, first = np.unique(key, axis=0, return_index=True); E = T[H[np.sort(first)]]; Y = U.copy(); lo = P[:, 1].min(); nv = len(U)
    def norms(Y): fn = np.cross(Y[E[:, 1]] - Y[E[:, 0]], Y[E[:, 2]] - Y[E[:, 0]]); vn = np.zeros((nv, 3)); [np.add.at(vn, E[:, a], fn) for a in range(3)]; return fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None], vn / np.maximum(np.linalg.norm(vn, axis=1), 1e-12)[:, None], np.linalg.norm(fn, axis=1) / 2
    N0 = norms(U)[1]; off = np.zeros(nv); ed = np.unique(np.sort(np.concatenate([E[:, [0, 1]], E[:, [1, 2]], E[:, [2, 0]]]), 1), axis=0)
    for it in range(6):
        fn, _, ar = norms(Y); q = np.einsum('ba,fax->fbx', B2, Y[E]).reshape(-1, 3); f = np.repeat(np.arange(len(E)), len(B2)); d, i = CL[0].query(np.c_[q, fn[f] * .02]); sf = SF[i]; r = ((S[i] - q) * n[sf]).sum(1); w = (np.abs(S[i] - q).max(1) < .03) * ((n[sf] * fn[f]).sum(1) > .5) * np.clip((op[sf] - .2) / .25, 0, 1) * np.sqrt(ar[f])
        if it == 0: r0 = r[w > 0]
        A = csr_matrix(((np.tile(B2, (len(E), 1)) * np.einsum('fax,fx->fa', N0[E][f], n[sf])).ravel(), (np.repeat(np.arange(len(q)), 3), E[f].ravel())), (len(q), nv)); s = np.sqrt(ar.mean() * len(B2)); L = csr_matrix((np.r_[np.ones(len(ed)), -np.ones(len(ed))] * .25 * s, (np.r_[np.arange(len(ed))] .repeat(1).tolist() * 2, np.r_[ed[:, 0], ed[:, 1]])), (len(ed), nv))
        x = lsqr(vstack([diags(w) @ A, L, diags(np.full(nv, .15 * s))]), np.r_[w * (r + A @ off), np.zeros(len(ed) + nv)], iter_lim=300)[0]; off = np.clip(x, -cap / 2, cap); Y = U + N0 * off[:, None]; Y[:, 1] = np.maximum(Y[:, 1], np.minimum(U[:, 1], lo)); Y[U[:, 1] < lo + .004] = U[U[:, 1] < lo + .004]
    r = r[w > 0]; print(f'FIT LOD{k}: {nv} points, moved p50 {np.percentile(np.abs(off), 50) * 1000:.1f} p95 {np.percentile(np.abs(off), 95) * 1000:.1f} max {np.abs(off).max() * 1000:.1f} mm; surface against LOD0 mean {r0.mean() * 1000:+.2f} -> {r.mean() * 1000:+.2f}, rms {np.sqrt((r0 ** 2).mean()) * 1000:.2f} -> {np.sqrt((r ** 2).mean()) * 1000:.2f} mm')
    tr = cKDTree(U)
    for mm in (m, g.lod(k, True)):
        for p in mm['primitives']: v = g.acc(p['attributes']['POSITION']); d, i = tr.query(v); v = np.where((d < 2e-6)[:, None], Y[i], v); print('  ', mm['name'], 'points moved with it', (d < 2e-6).mean().round(3)); p['attributes']['POSITION'] = g.add(v, 'VEC3', 5126, True)
g.compact(); g.save(sys.argv[2])
