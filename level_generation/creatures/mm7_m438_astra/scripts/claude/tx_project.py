"""tx_project.py [set ...]: painted pictures (references_repaint/<set>_<view>.png) -> texels of the frozen UVs at 2048 (work/paint/proj_<set>.npz: idx, C, best). Each picture is first moved onto its render (shift, scale), only surface that the
view really sees is read, weight = angle^4, and all views are brought to one tone where they overlap (front is the measure)."""
from tx_sets import *
from scipy.optimize import minimize
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([G_(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .055; lab, _ = ndimage.label(g); e = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); g = ndimage.binary_opening(np.isin(lab, e[e > 0]), iterations=2); return ~ndimage.binary_dilation(g, iterations=1)
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
def mv(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
def run(name):
    OLDGEO[0] = name not in ('neck', 'blind')
    S = SETS[name]; sh = Sheet(S['sheet'], 2048); m = sh.m; f = m['f'].astype(int); item = items_of(S, m); Lo, span = layout(S, m, item); ti = item[sh.fid[sh.i]]; ti = np.where(sh.lin, -1, ti); own = np.flatnonzero(ti >= 0); X, Nn, xi = sh.p[own], sh.n[own], ti[own]; nv = len(Lo); C = np.zeros((len(own), nv, 3), 'f4'); W_ = np.zeros((len(own), nv), 'f4'); fr = np.flatnonzero(item >= 0); vn = list(Lo)
    for j, n in enumerate(vn):
        V = Lo[n]; im = Image.open(RP / f'{name}_{n}.png').convert('RGB').resize((SIZE, SIZE), Image.LANCZOS); p = np.zeros((len(f), 3, 3)); u = np.zeros((len(own), 3)); face = np.zeros(len(own))
        for i, t in enumerate(S['items']): k = np.flatnonzero(item == i); p[k] = pixels(S, V, span, i, m['v'][f[k]].reshape(-1, 3)).reshape(-1, 3, 3); k = xi == i; u[k] = pixels(S, V, span, i, X[k]); face[k] = -((Nn[k] @ t['R'].T) @ V['B'])[:, 2]
        ids, _, z = raster(p[fr].reshape(-1, 3), np.arange(3 * len(fr)).reshape(-1, 3), SIZE); sil = ids >= 0; dep = np.where(sil, 1 / np.maximum(z, 1e-9), 99.); fig = figure(im); sm = lambda q: G_(q.astype('f4'), 3)[::4, ::4]; A_, B_ = sm(fig), sm(sil)
        def cost(x): M, t = mv(B_.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A_, Mi, -Mi @ t, order=1) - B_) ** 2).mean()
        be = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=240)).x
        if np.abs(be[2:] - 1).max() > .04 or np.abs(be[:2]).max() > 22: print('  too far, picture stays', be.round(3)); be = np.array([0., 0., 1., 1.])
        M, t = mv(SIZE, be); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5; print(f'{name}_{n}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {be[0]:.1f},{be[1]:.1f}, scale {be[2]:.4f},{be[3]:.4f}', flush=True)
        good = ndimage.binary_erosion(sil & mf, iterations=2); al = al[tuple(ndimage.distance_transform_edt(~good, return_distances=False, return_indices=True))]; e = ndimage.distance_transform_edt(sil); st = ndimage.maximum_filter(np.where(sil, dep, 33), 3) - ndimage.minimum_filter(np.where(sil, dep, 31), 3); st = np.where(ndimage.binary_erosion(sil), ndimage.maximum_filter(np.where(sil, dep, 0), 3) - ndimage.minimum_filter(np.where(sil, dep, 99), 3), 0); inn = ndimage.distance_transform_edt(st < .015 * span + .004)
        co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda q: ndimage.map_coordinates(q, co, order=1, mode='nearest'); near = ndimage.minimum_filter(dep, 3); vis = u[:, 2] - smp(np.where(near > 90, 0, near)) < S['tol']
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W_[:, j] = vis * ss(.12, .62, face) * ss(.8, 4, np.minimum(smp(e), smp(inn)))
    blue = (C[..., 2] > C[..., 0] * (1.28 if name in ('face', 'torso', 'arms', 'hand', 'feet', 'club', 'neck', 'wounds', 'blind') else 1.04)) & (C.max(2) > .12); W_[blue] = 0; print(f'  background colour rejected on {blue.mean():.4f} of the samples')
    if name == 'face':                  # eyes, nose and mouth from the front picture alone
        k = (1 - ss(.040, .055, np.abs(X[:, 0]))) * ss(1.525, 1.540, X[:, 2]) * ss(1.665, 1.650, X[:, 2]) * ss(-.055, -.075, X[:, 1]) * ss(.03, .12, W_[:, 0]); W_[:, 1:] *= (1 - k)[:, None]
    g = np.ones((nv, 3)); done = [0]
    for j in range(1, nv):
        nu, de = [], []
        for r in done:
            q = np.minimum(W_[:, j], W_[:, r]) > .25
            if q.sum() > 300: nu.append(np.median(C[q, r] * g[r], 0) * q.sum()); de.append(np.median(C[q, j], 0) * q.sum())
        if nu: g[j] = np.clip(np.sum(nu, 0) / np.maximum(np.sum(de, 0), 1e-4), .72, 1.38)
        done.append(j)
    C *= g[None]; w = W_ ** 4; best = W_.max(1); out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; np.savez(PT / f'proj_{name}.npz', idx=own, C=out.astype('f4'), best=best.astype('f4')); print(f'{name}: gains {g.mean(1).round(2).tolist()}, seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}', flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or SETS: run(n)
