"""bake.py <Head|Body|Bill>: per texel of the locked UVs the direction of the dense surface (rays along the smooth normal, part by part, so parts never catch each other), its height over the game mesh, and the occlusion
by the whole figure (cosine rays up to 9 cm). Normals are solved in the frame of the game's shader (unit vectors along +u and -v of the face, vertex normal). -> work/tex/bake_<set>.npz (n, h, ao)."""
from tx import *
sys.path.insert(0, str(D.parent)); from geo import Tree
from scipy.ndimage import distance_transform_edt, gaussian_filter
which = sys.argv[1]; g, t = texels(which); N = SIZE[which]; own = t['face'] >= 0; F = t['face'][own]; X = t['pos'][own].astype(float); M = t['nor'][own].astype(float); tg = g['tag'][F]; lin = g['lin'][F]; H = M.copy(); hgt = np.zeros(len(X)); miss = np.zeros(len(X), bool)
REACH = dict(FleeceL=.016, FleeceR=.016, Hem=.013, Lock=.007, Skin=.010, Doublet=.012, Skirt=.010, Hose=.012, Root=.008, Ring=.006, Eye=.002, Haft=.008, Blade=.010, Iron=.006, Belt=.010, Buckle=.006)
for n in np.unique(tg):
    k = np.flatnonzero((tg == n) & ~lin)
    if not len(k): continue
    v, f, nn = high(n); T = Tree(v, f); e = REACH.get(n, .008); bar = lambda i, q: (lambda a, b, c: (lambda v0, v1, v2: (lambda d00, d01, d11, d20, d21: (lambda de: (lambda y, z: np.stack([1 - y - z, y, z], 1))((d11 * d20 - d01 * d21) / de, (d00 * d21 - d01 * d20) / de))(d00 * d11 - d01 * d01 + 1e-20))((v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1), (v2 * v0).sum(1), (v2 * v1).sum(1)))(b - a, c - a, q - a))(v[f[i, 0]], v[f[i, 1]], v[f[i, 2]])
    d, i, _ = T.ray(X[k] + M[k] * e, -M[k], 2.2 * e); ok = np.isfinite(d) & (d < 2.2 * e) & (i >= 0); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ok &= (fn[np.maximum(i, 0)] * M[k]).sum(1) > 0; q = X[k] + M[k] * (e - d)[:, None]; r = np.zeros((len(k), 3)); j = np.flatnonzero(ok); r[j] = un((nn[f[i[j]]] * bar(i[j], q[j]).clip(0, 1)[..., None]).sum(1)); hgt[k[j]] = e - d[j]
    j = np.flatnonzero(~ok); 
    if len(j): _, i2, p2, _, n2 = T.near(X[k[j]], .05); r[j] = n2; hgt[k[j]] = 0
    H[k] = r; miss[k] = (r * M[k]).sum(1) < .12; print(which, n, len(k), 'texels, by nearest point', round(float((~ok).mean()), 3), 'turned away', round(float(miss[k].mean()), 3), flush=True)
A = np.stack([t['du'][F], -t['dv'][F], M], 2).astype(float); c = np.linalg.solve(A + 1e-9 * np.eye(3), H[..., None])[..., 0]; c[lin] = [0, 0, 1]; c = un(c); c[:, 2] = np.maximum(c[:, 2], .28); c = un(c); im = np.zeros((N, N, 3), 'f4'); im[own] = c; bad = np.zeros((N, N), bool); bad[own] = miss
i = distance_transform_edt(bad | ~own, return_distances=False, return_indices=True); im = np.where((bad & own)[..., None], im[tuple(i)], im); hi = np.zeros((N, N), 'f4'); hi[own] = hgt
# occlusion: dense parts together; the wool stands in with the game mesh
V, FF, o = [], [], 0
for n in (('Haft', 'Blade', 'Iron') if which == 'Bill' else ('Skin', 'Doublet', 'Skirt', 'Lining', 'FleeceL', 'FleeceR', 'Hem', 'Belt', 'Buckle', 'CuffL', 'CuffR', 'StudL', 'StudR', 'Hose', 'Eye', 'BootL', 'BootR', 'SoleL', 'SoleR', 'Lock', 'Root', 'Ring')): v, f, _ = high(n); V.append(v); FF.append(f + o); o += len(v)
T = Tree(np.vstack(V), np.vstack(FF)); st = 2 if N > 1500 else 1; gy, gx = np.mgrid[0:N:st, 0:N:st]; m = own[::st, ::st]; idx = np.full((N, N), -1); idx[own] = np.arange(len(X)); idx = idx[::st, ::st][m]; hn = np.where(miss[idx][:, None], M[idx], H[idx]); p0 = X[idx] + M[idx] * np.maximum(hgt[idx], 0)[:, None] + hn * .0012; r = np.random.default_rng(4); acc = np.zeros(len(idx)); a_ = un(np.cross(hn, np.where(np.abs(hn[:, :1]) < .7, [[1., 0, 0]], [[0, 1., 0]]))); b_ = np.cross(hn, a_); R = 40
for j in range(R):
    ph = 2 * np.pi * ((j * .618034 + r.uniform(0, 1, len(idx))) % 1); s = np.sqrt((j + .5) / R); D_ = a_ * (s * np.cos(ph))[:, None] + b_ * (s * np.sin(ph))[:, None] + hn * np.sqrt(1 - s * s); d = T.ray(p0, D_, .09)[0]; acc += np.where(d < .09, 1 - np.clip(d / .09, 0, 1) ** .7, 0)
ao = np.ones(m.shape, 'f4'); ao[m] = 1 - acc / R; i = distance_transform_edt(~m, return_distances=False, return_indices=True); ao = gaussian_filter(ao[tuple(i)], .7); ao = np.kron(ao, np.ones((st, st), 'f4'))[:N, :N]; np.savez(W / f'bake_{which}.npz', n=im, h=hi, ao=gaussian_filter(ao, .6 * st)); print('BAKED', which, 'occlusion', np.percentile(ao[own], [5, 50, 95]).round(2))
