"""fit.py <lined.glb> <tucked.glb> <out.glb> [cap2 mm] [cap3 mm]: LOD2 and LOD3. A collapse without new points only cuts corners off, so a coarse limb is thinner than LOD0's. Moves the common points of the far
meshes (least squares, point to plane, same part and facing only) until their surface lies on LOD0's again. What tuck.py moved, the spikes and everything on the floor stay. Faces, UVs, weights, shadow meshes: untouched."""
import json, sys; from pathlib import Path
import numpy as np; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix, vstack, identity; from scipy.sparse.linalg import spsolve
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import glb; sys.path.insert(0, __import__('os').environ.get('REDUCE_PROJECT', str(H.parents[1])) + '/scripts/reduce'); from parts import g, V, never
cfg = json.loads((Path(__import__('os').environ.get('REDUCE_PROJECT', H.parents[1])) / 'work/reduce/config.json').read_text()); N = cfg['node']; src, tuck, out = sys.argv[1:4]; CAP = {'2': float(sys.argv[4]) / 1000 if len(sys.argv) > 4 else .008, '3': float(sys.argv[5]) / 1000 if len(sys.argv) > 5 else .014}
d, B = glb.load(src); e, E = glb.load(tuck); names = np.array([str(x) for x in g['parts']]); vp = g['part']; F0 = g['f']; ft = cKDTree(V); un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
fn = np.cross(V[F0[:, 1]] - V[F0[:, 0]], V[F0[:, 2]] - V[F0[:, 0]]); ar = np.linalg.norm(fn, axis=1) / 2; fn = un(fn); rng = np.random.default_rng(0); vis = ~never; k = rng.choice(len(F0), 60000, p=ar * vis / (ar * vis).sum()); w = rng.dirichlet([1, 1, 1], len(k)); S = np.einsum('nc,ncx->nx', w, V[F0[k]]); SN = fn[k]; SP = vp[F0[k, 0]]
def nearest(P, N_, X, f):
    """Nearest point of each P on the triangles X[f] that face the same way: triangle, barycentric."""
    a, b, c = X[f[:, 0]], X[f[:, 1]], X[f[:, 2]]; n = un(np.cross(b - a, c - a)); W = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]]) / np.array([[3], [6], [6], [6]]); q = np.concatenate([w_[0] * a + w_[1] * b + w_[2] * c for w_ in W]); K = min(12, len(q)); j = cKDTree(q).query(P, k=K)[1].reshape(len(P), -1) % len(f); best = np.full(len(P), 1e9); tr = np.zeros(len(P), int); ba = np.zeros((len(P), 3))
    for i in range(j.shape[1]):
        t = j[:, i]; A, e1, e2 = a[t], b[t] - a[t], c[t] - a[t]; r = P - A; g11, g12, g22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); d1, d2 = (r * e1).sum(1), (r * e2).sum(1); D = np.maximum(g11 * g22 - g12 ** 2, 1e-20); u = (g22 * d1 - g12 * d2) / D; v = (g11 * d2 - g12 * d1) / D; y = np.clip(np.c_[1 - u - v, u, v], 0, None); y /= y.sum(1, keepdims=True); z = np.einsum('nc,ncx->nx', y, X[f[t]]); s = np.linalg.norm(P - z, axis=1) + np.where((n[t] * N_).sum(1) < .2, 9, 0); m = s < best; best[m], tr[m], ba[m] = s[m], t[m], y[m]
    return tr, ba, best, n
for m, m2 in zip(d['meshes'], e['meshes']):
    if m['name'] not in (N + '_LOD2', N + '_LOD3'): continue
    Xs = [glb.acc(d, B, p['attributes']['POSITION']).astype(float) for p in m['primitives']]; Ts = [glb.acc(e, E, p['attributes']['POSITION']).astype(float) for p in m2['primitives']]; Fs = [glb.acc(d, B, p['indices']).reshape(-1, 3).astype(int) for p in m['primitives']]; o = np.cumsum([0] + [len(x) for x in Xs]); X = np.concatenate(Xs); F = np.concatenate([f + a for f, a in zip(Fs, o)]); moved = np.linalg.norm(np.concatenate(Ts) - X, axis=1)
    dv, iv = ft.query(X); off = dv > 1e-4; assert off.mean() < .05, off.mean(); key = np.c_[X.round(5), vp[iv]]; q, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)[:3]; inv = inv.reshape(-1); Y = X[first].copy(); part = vp[iv[first]]; f = inv[F]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    fixed = np.zeros(len(Y), bool); np.logical_or.at(fixed, inv, (moved > .0005) | off); fixed |= np.array([any(x in names[a] for x in cfg.get('fit_fixed', ['spikes', 'Plume'])) for a in part]) | (Y[:, 1] < V[:, 1].min() + .03)
    roll = lambda t: np.array([np.roll(x, -x.argmin()) for x in t]); f = np.unique(roll(f), axis=0); have = {tuple(x) for x in f}; tn = np.cross(Y[f[:, 1]] - Y[f[:, 0]], Y[f[:, 2]] - Y[f[:, 0]]); n0 = un(np.stack([np.zeros(3)] * len(Y))); near = ft.query(Y[f].mean(1)); fc = cKDTree(V[F0].mean(1)).query(Y[f].mean(1), k=8)[1]; same = (np.einsum('tkc,tc->tk', fn[fc], un(tn)) > .2).sum(1); twin = np.array([tuple(np.roll(x[::-1], -x[::-1].argmin())) in have for x in f]); keep = ~twin | (same >= 4); f = f[keep]      # the lining twins do not pull
    Z = Y.copy(); cap = CAP[m['name'][-1]]; rep = []
    for it in range(4):
        rows, rhs, wt = [], [], []; fp = part[f[:, 0]]; tot = [0., 0]
        for a in np.unique(fp):
            s = SP == a; t = f[fp == a]
            if s.sum() < 8 or len(t) < 2: continue
            tr, ba, dist, n = nearest(S[s], SN[s], Z, t); ok = dist < .05; r = ((S[s] - np.einsum('nc,ncx->nx', ba, Z[t[tr]])) * n[tr]).sum(1); r = np.clip(r, -.03, .03); tot[0] += np.abs(r[ok]).sum(); tot[1] += ok.sum()
            for c in range(3):
                for x in range(3): rows.append((np.flatnonzero(ok) + sum(len(z) for z in rhs), t[tr[ok], c] * 3 + x, ba[ok, c] * n[tr[ok], x]))
            rhs.append(np.where(ok, r, 0))
        b = np.concatenate(rhs); R, C, D = (np.concatenate([z[i] for z in rows]) for i in range(3)); A = coo_matrix((D, (R, C)), (len(b), 3 * len(Y))).tocsr(); lam = .15 * len(b) / len(Y); M = A.T @ A + lam * identity(3 * len(Y)); u = spsolve(M.tocsc(), A.T @ b - lam * .3 * (Z - Y).ravel()).reshape(-1, 3); u[fixed] = 0; D = Z + u - Y; l = np.linalg.norm(D, axis=1); D *= np.minimum(1, cap / np.maximum(l, 1e-12))[:, None]; Z = Y + D; rep.append(tot[0] / tot[1] * 1000)
    n1 = np.cross(Z[f[:, 1]] - Z[f[:, 0]], Z[f[:, 2]] - Z[f[:, 0]]); n0 = np.cross(Y[f[:, 1]] - Y[f[:, 0]], Y[f[:, 2]] - Y[f[:, 0]]); bad = (un(n0) * un(n1)).sum(1) < .3; D = Z - Y; D[np.unique(f[bad])] = 0
    print('FIT', m['name'], 'mean distance to LOD0 mm', [round(x, 2) for x in rep], 'points moved mean', round(float(np.linalg.norm(D, axis=1).mean() * 1000), 2), 'turned faces left alone', int(bad.sum()))
    for p, T, i, j in zip(m2['primitives'], Ts, o, o[1:]):
        x = (T + D[inv[i:j]]).astype('<f4'); a = e['accessors'][p['attributes']['POSITION']]; v = e['bufferViews'][a['bufferView']]; s = v.get('byteOffset', 0) + a.get('byteOffset', 0); assert v.get('byteStride', 12) == 12; E[s:s + x.nbytes] = x.tobytes(); a['min'], a['max'] = x.min(0).tolist(), x.max(0).tolist()
glb.save(out, e, E)
