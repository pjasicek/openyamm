"""matcol.py <Body|Head|Sword>: what the detailed model has under every texel (a ray along the normal, as the bake does): material, relief, folds, number of the bandage strip
-> work/<set>_mat.npz and work/<set>_flat.png, the plain colours of the paint views (they only tell the painter what is what)."""
import sys
from geo import *
from PIL import Image
from scipy import ndimage
import raster, sets
which = sys.argv[1]; N = 2048; R = raster.load(which, N); own = R['face'] >= 0; H = np.load(P / 'work/frozen/high.npz'); MN = [str(x) for x in H['names']]; pos, nor = R['pos'][own].astype(float), R['nor'][own].astype(float); nm = np.array(sets.NAMES)[R['part'][own]]; n = len(pos); mat = np.full(n, MN.index('hole'), 'i2'); hh, cf, cb, idn = (np.zeros(n, 'f4') for _ in range(4)); BOTH = dict(Belt=('Belt', 'Stone'), Stone=('Stone', 'Belt'))
SRC = lambda x: BOTH.get(x) or (('Skin',) if x.split('.')[0] in ('Torso', 'Arm', 'Hand', 'Leg', 'Foot') else (x[:-2],) if x.endswith('In') else (x if x + '|v' in H.files else x.split('.')[0],))
EXT = dict(Head=.010, Torso=.016, Arm=.011, Hand=.0045, Leg=.013, Foot=.007, Mantle=.024, MantleIn=.012, LoinF=.009, LoinFIn=.009, LoinB=.009, LoinBIn=.009, Belt=.008, Stone=.006, Chain=.008, Armlet=.008, AnkleRing=.008, Knee=.010, Ends=.006, Teeth=.003, Hair=.006, Blade=.004, Hilt=.006)
groups = {}
for x in np.unique(nm): groups.setdefault(SRC(x), []).append(x)
for src, labs in groups.items():
    if src[0].startswith('Eye'): mat[np.isin(nm, labs)] = MN.index('eye'); continue
    V, F, A, o = [], [], [], 0
    for s in src: V.append(H[s + '|v']); F.append(H[s + '|f'] + o); A.append(np.c_[H[s + '|m'], H[s + '|h'], H[s + '|c'], H[s + '|i']]); o += len(V[-1])
    V, F, A = np.vstack(V), np.vstack(F), np.vstack(A); T = Tree(V, F)
    T0 = T
    for x in labs:
        k = np.flatnonzero(nm == x); e = EXT[x.split('.')[0]]
        if x.startswith(('Mantle', 'Loin')):      # two layers of cloth: only the faces that look the way of this one
            from scipy.spatial import cKDTree
            c_ = V[F].mean(1); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; j = cKDTree(pos[k][::7]).query(c_)[1]; T = Tree(V, F[(fn * nor[k][::7][j]).sum(1) > -.1])
        else: T = T0
        t, i, _ = T.ray(pos[k] + nor[k] * e, -nor[k], 2.5 * e); ok = i >= 0; q = pos[k] + nor[k] * (e - np.nan_to_num(t))[:, None]; miss = ~ok; free = x in ('Chain', 'Hair')
        if miss.any() and not free: q[miss] = pos[k][miss]
        _, i2, _, w, _ = T.near(q, .05); w = np.asarray(w, float); f = T.f[np.maximum(i2, 0)]; g = (i2 >= 0) & (ok | (not free)); a = A[f]; v = (a * w[..., None]).sum(1); top = a[np.arange(len(k)), w.argmax(1)]
        kk = k[g]; mat[kk] = top[g, 0]; hh[kk], cf[kk], cb[kk] = v[g, 1], v[g, 2], v[g, 3]; idn[kk] = top[g, 4]; print(f'{x:10s} texels {len(k):7d} ray missed {miss.mean():.3f}')
        if x.endswith('In'): mat[k] = MN.index('clothin')
if which == 'Head':      # the inside of the mouth: between the lips, behind the teeth
    x_, y_, z_ = pos.T; m = (nm == 'Head') & (np.abs(x_) < .036) & (np.abs(z_ - 1.7975) < .024) & (y_ > -.2495) & (y_ < -.12); mat[m] = MN.index('mouth')
C = dict(skin=(.47, .49, .46), band=(.56, .57, .47), leather=(.16, .10, .075), gap=(.06, .05, .04), eye=(.78, .79, .72), tooth=(.74, .66, .46), mouth=(.12, .05, .04), hair=(.72, .74, .72), cloth=(.42, .55, .24), clothin=(.34, .08, .09), gold=(.80, .56, .20), stone=(.62, .05, .07), hole=(.08, .06, .05), blade=(.72, .68, .55), hilt=(.26, .10, .07)); C = np.array([C[x] for x in MN])
col = C[mat].copy(); b = mat == MN.index('band'); col[b] *= (.90 + .20 * ((idn[b] * .6180339) % 1))[:, None]
print({x: int((mat == i).sum()) for i, x in enumerate(MN) if (mat == i).any()}); M = np.full((N, N), -1, 'i2'); M[own] = mat; full = lambda a: (lambda z: (z.__setitem__(own, a), z)[1])(np.zeros((N, N), 'f4')); np.savez_compressed(P / f'work/{which}_mat.npz', mat=M, names=MN, h=full(hh), fine=full(cf), broad=full(cb), idn=full(idn)); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); im = np.zeros((N, N, 3)); im[own] = col; Image.fromarray((im[tuple(near)] * 255).clip(0, 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
