"""skywhere.py [step] <spec of skyparts.py>: for every sky ray through the torso the open edge it passes closest to: part, height, side at rest"""
import sys; step, spec, *_ = sys.argv[1:]; sys.argv = ['skyparts.py']; from skyparts import *; step = int(step)
v, w, f, pt = level(spec); E = []
for q in np.unique(pt):
    a = f[pt == q]; U, i = np.unique(np.round(v, 5), axis=0, return_inverse=True); i = i.ravel(); k = np.sort(a[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); kk = np.sort(i[k], 1); n = Counter(map(tuple, kk)); E += [(q, *k[j]) for j in range(len(k)) if n[tuple(kk[j])] == 1]
E = np.array(E); t_ = np.linspace(0, 1, 9)[None, :, None]; out = Counter(); ex = {}
for k in clips:
    R, p = c[k + '|R'], c[k + '|p']
    for fr in range(0, len(R), step):
        J = R[fr].shape[0]; Tm = p[fr] - np.einsum('jab,jb->ja', R[fr], H); X = np.einsum('vj,vja->va', w[:, :J], np.einsum('jab,vb->vja', R[fr], v) + Tm); T = bvh.Tree(X, f); fn = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]); S = X[E[:, 1]][:, None] * (1 - t_) + X[E[:, 2]][:, None] * t_; S0 = v[E[:, 1]][:, None] * (1 - t_) + v[E[:, 2]][:, None] * t_
        for az in range(0, 360, 45):
            z_, e_ = np.radians(az), np.radians(5); D = np.array([np.sin(z_) * np.cos(e_), np.cos(z_) * np.cos(e_), -np.sin(e_)]); u = nrm(np.cross(D, [0, 0, 1.])); w_ = np.cross(u, D); Y = X[f].reshape(-1, 3); a, b = Y @ u, Y @ w_; gx, gy = np.meshgrid(np.arange(a.min(), a.max(), cell), np.arange(b.min(), b.max(), cell)); O = gx.reshape(-1, 1) * u + gy.reshape(-1, 1) * w_ + D * ((Y @ D).min() - .1); n = len(O); first = np.full(n, -1); solid = np.zeros(n, bool); live = np.arange(n); off = np.zeros(n); dep = np.zeros(n)
            for _ in range(40):
                t, h, _x = T.trace(O[live] + D * off[live][:, None], np.tile(D, (len(live), 1)), 9., 0); m = h >= 0; live, t, h = live[m], t[m], h[m]
                if not len(live): break
                new = first[live] < 0; first[live[new]] = h[new]; dep[live[new]] = t[new]; fro = (fn[h] @ D) <= 0; solid[live[fro]] = 1; off[live] += t + 1e-4; live = live[~fro]
            I = ((first >= 0) & ~solid).reshape(gx.shape); I &= ndimage.binary_erosion(ndimage.binary_fill_holes(solid.reshape(gx.shape) | I), np.ones((3, 3)))
            for i in np.flatnonzero(I.ravel()):
                if PN[pt[first[i]]] not in TORSO: continue
                q = S.reshape(-1, 3) - O[i]; s = q @ D; d = np.linalg.norm(q - s[:, None] * D, axis=1) + np.where(s > dep[i] - .01, 9, 0); j = d.argmin(); r = S0.reshape(-1, 3)[j]; key = (PN[E[j // 9, 0]], round(float(r[2]) / .03) * .03, 'R' if r[0] < -.04 else 'L' if r[0] > .04 else 'mid', 'front' if r[1] < 0 else 'back'); out[key] += 1; ex.setdefault(key, (k, fr, az))
print('SKY', spec, sum(out.values())); [print('SKY  ', a[0], 'z %.2f' % a[1], a[2], a[3], n, ex[a]) for a, n in out.most_common(16)]
