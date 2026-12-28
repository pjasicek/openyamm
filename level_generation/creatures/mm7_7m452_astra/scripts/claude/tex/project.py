"""project.py [set ...]: painted pictures (references_repaint/<set>_<view>.png) -> texels of the locked UVs. Each picture is first moved onto its render (shift and scale of the outline), then only texels the view really sees
take colour from it, by how squarely it sees them; the views of a set are brought to one tone where they overlap. -> work/tex/proj_<set>.npz (idx, C, best). Several sets at once: one process per set."""
from tx import *
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
G = ndimage.gaussian_filter; LU = np.array([.2126, .7152, .0722]); BG = None
SHARP = dict(knot=24, hem=24, fleece=24, tunic=16, skirt=16, hose=16, boots=10, cuffs=10, belt=10, face=5, haft=8)      # pattern, wool and hair come from one picture: two paintings of them do not mix
def figure(a):
    b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([G(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .06; g = ndimage.binary_opening(g, iterations=2); lab, n = ndimage.label(g); sz = np.bincount(lab.ravel(), minlength=n + 1); sz[0] = 0; return ~np.isin(lab, np.flatnonzero(sz > 400))
def warp(x): c = S / 2; Mi = np.diag([1 / x[3], 1 / x[2]]); return Mi, np.array([c - (c + x[1]) / x[3], c - (c + x[0]) / x[2]])
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
def run(s):
    D_ = SETS[s]; which = D_['at']; g, t = texels(which); own = np.flatnonzero(t['face'].ravel() >= 0); F = t['face'].ravel()[own]; X = t['pos'].reshape(-1, 3)[own].astype(float); M = t['nor'].reshape(-1, 3)[own].astype(float); hb = np.load(W / f'bake_{which}.npz')['h'].ravel()[own]; X = X + M * hb[:, None]
    item = np.full(len(X), -1)
    for i, it in enumerate(D_['items']): k = np.isin(g['tag'][F], it[0]) & ~g['lin'][F]; k &= it[1](X) if it[1] else True; item[k & (item < 0)] = i
    k = item >= 0; own, F, X, M, item = own[k], F[k], X[k], M[k], item[k]; vs = list(D_['views']); C = np.zeros((len(X), len(vs), 3), 'f4'); Wt = np.zeros((len(X), len(vs)), 'f4'); uv = g['uv'] * SIZE[which]; T = g['v'][g['f']]; ta = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); e1, e2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; ua = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]); dens = np.sqrt(np.median(ua[np.unique(F)] / np.maximum(ta[np.unique(F)], 1e-12)))
    for j, vw in enumerate(vs):
        f = IN / f'{s}_{vw}.png'
        if not f.exists(): print('MISSING', f.name); continue
        v = View(s, vw); d = np.load(O / f'{s}_{vw}.npz'); dep, it_ = d['dep'], d['it']; sil = dep > -8; im = np.asarray(Image.open(f).convert('RGB').resize((S, S), Image.LANCZOS), 'f4') / 255; fig = figure(im); sm = lambda m: G(m.astype('f4'), 3)[::4, ::4]; A_, B_ = sm(fig), sm(sil)
        def cost(x): Mi, o = warp(x); return ((ndimage.affine_transform(A_, Mi, o / 4, output_shape=B_.shape, order=1) - B_) ** 2).mean()
        b = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=240)).x; far = np.abs(b[2:] - 1).max() > .045 or np.abs(b[:2]).max() > 25
        if far: print('FAR', s, vw, b.round(3)); b = np.array([0, 0, 1., 1.])
        Mi, o = warp(b); al = np.stack([ndimage.affine_transform(im[..., c], Mi, o, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, o, order=1) > .5
        print(f'{s}_{vw}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {b[0]:.1f},{b[1]:.1f}, scale {b[2]:.4f},{b[3]:.4f}', flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(W / f'al/{s}_{vw}.png')
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]; sg = .42 * S / v.size / dens; al = np.stack([G(al[..., c], sg) for c in range(3)], -1) if sg > .45 else al
        z = np.where(sil, dep, -9); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); e = np.minimum(ndimage.distance_transform_edt(sil), ndimage.distance_transform_edt(step < .02)); p = np.zeros((len(X), 3)); face = np.zeros(len(X)); cut = v.cut(X)
        for i in range(len(D_['items'])): k = item == i; p[k] = v.px(X[k], i); face[k] = np.einsum('ij,ij->i', v.frame(X[k], i)[:, 2], M[k])
        co = [p[:, 1] - .5, p[:, 0] - .5]; smp = lambda m, o=1: ndimage.map_coordinates(m, co, order=o, mode='nearest'); r, c = (np.clip(np.floor(q).astype(int), 0, S - 1) for q in (p[:, 1], p[:, 0])); vis = cut & (np.abs(p[:, 2] - ndimage.grey_closing(z, (3, 3))[r, c]) < D_['tol']) & (it_[r, c] == item)
        for q in range(3): C[:, j, q] = smp(al[..., q])
        w = vis * ss(.12, .75, face) * ss(1, 5, smp(e.astype('f4')))
        if v.cyl: a = np.arctan2(X[:, 0], -(X[:, 1] - YC)); da = np.abs((a - math.radians(v.az) + np.pi) % (2 * np.pi) - np.pi); w = w * (.15 + .85 * ss(math.radians(D_['span']), math.radians(36), da))
        Wt[:, j] = w
    if s == 'face':                        # eyes, nose, mouth: the front picture alone
        k = (1 - ss(.040, .054, np.abs(X[:, 0]))) * ss(1.505, 1.520, X[:, 2]) * (1 - ss(1.655, 1.675, X[:, 2])) * (X[:, 1] < -.055) * ss(.04, .15, Wt[:, 0]); Wt[:, 1:] *= (1 - k)[:, None]
    n = len(vs); A, B = [np.eye(n)[0] * 50], [np.zeros(3)]
    for a in range(n):
        for b in range(a):
            m = np.minimum(Wt[:, a], Wt[:, b]) > .25
            if m.sum() > 300: q = math.sqrt(m.sum()) / 30; A.append((np.eye(n)[a] - np.eye(n)[b]) * q); B.append(np.log(np.maximum(np.median(C[m, b], 0), .01) / np.maximum(np.median(C[m, a], 0), .01)) * q)
    A.append(np.ones(n) * .5); B.append(np.zeros(3)); A += list(np.eye(n) * .3); B += [np.zeros(3)] * n; gain = np.exp(np.linalg.lstsq(np.array(A), np.array(B), rcond=None)[0]).clip(.7, 1.4); gain = np.ones_like(gain) if s == 'blade' else gain; print(s, 'gains', dict(zip(vs, gain.round(2).tolist()))); C *= gain[None]; best = Wt.max(1); w = (Wt.astype(float) / np.maximum(best[:, None], 1e-6)) ** SHARP.get(s, 4)
    out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-9)[:, None]; np.savez(W / f'proj_{s}.npz', idx=own, C=out.astype('f4'), best=best.astype('f4')); print(f'PROJ {s}: texels {len(X)}, seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}, atlas {dens:.0f} px per metre', flush=True)
if __name__ == '__main__':
    (W / 'al').mkdir(exist_ok=True)
    for s in sys.argv[1:] or SETS: run(s)
