"""matcol.py <Body|Head>: material of every texel from its part and rest place -> work/<set>_mat.npz and work/<set>_flat.png, the plain colours of the paint views (they only tell the painter what is what)."""
import sys
from geo import *
from PIL import Image
from scipy import ndimage
import raster, sets
which = sys.argv[1]; N = 2048; R = raster.load(which, N); own = R['face'] >= 0; q = np.load(P / f'work/frozen/geo_{which}.npz'); part = R['part'][own]; pos = R['pos'][own].astype(float); nm = np.array(sets.NAMES)[part]; base = np.array([x.split('.')[0] for x in nm]); x, y, z = pos.T; ax = np.abs(x)
MN = ['skin', 'lip', 'brow', 'eye', 'mouth', 'gum', 'tooth', 'tongue', 'claw', 'hide', 'hidein', 'cloth', 'clothin', 'leather', 'bone', 'web', 'horn']; mat = np.zeros(len(x), int); put = lambda k, n: mat.__setitem__(k, MN.index(n))
for b, n in dict(Eye='eye', Mouth='mouth', GumUp='gum', GumLow='gum', TeethUp='tooth', TeethLow='tooth', Tongue='tongue', Vest='hide', VestIn='hidein', Trousers='cloth', TrousersIn='clothin', Belt='leather', Clasp='bone', Web='web', Spine1='horn', Spine2='horn', Spine3='horn').items(): put(base == b, n)
if which == 'Body':      # claws: the last stretch of every finger and toe
    g = np.load(P / 'work/frozen/rig.npz'); G = {str(n): p for n, p in zip(g['names'], g['pos'])}; V, W, NM = g['v'], g['w'], [str(n) for n in g['names']]
    for s in 'LR':
        for f in range(1, 6): j = NM.index(f'B_{s}_Finger{f}{2 if f == 1 else 3}'); i = np.flatnonzero(W[:, j] > .6); tip = V[i[np.linalg.norm(V[i] - G[NM[j]], axis=1).argmax()]]; u = un(tip - G[NM[j]]); t = (tip - pos) @ u; d = np.linalg.norm(tip - pos - np.outer(t, u), axis=1); put((base == 'Hand') & (t < .0235) & (t > -.004) & (d < .016), 'claw')
C = np.array([[.60, .67, .75], [.47, .47, .55], [.16, .14, .16], [.62, .07, .05], [.12, .03, .03], [.35, .10, .11], [.80, .75, .60], [.38, .11, .12], [.62, .64, .62], [.34, .15, .10], [.20, .09, .06], [.16, .32, .16], [.10, .20, .10], [.17, .10, .07], [.80, .70, .52], [.56, .47, .36], [.25, .11, .08]])
if which == 'Head':
    zh = (z - .028) * 1e3; fr = (base == 'Head') & (y < -.17); r = np.hypot(x * 1e3 / 23.5, (zh - 1646) / 36.); put(fr & (r < 1.03) & (y < -.165), 'lip')
    bz = np.interp(ax * 1e3, [10, 18, 42, 66, 76], [1764, 1766, 1773, 1775, 1772]); bw = np.interp(ax * 1e3, [10, 20, 45, 66, 76], [1.5, 3.4, 3.2, 2.2, .6]); put((base == 'Head') & (y < -.13) & (np.abs(zh - bz) < bw) & (ax > .011) & (ax < .075), 'brow')
col = C[mat].copy()
if which == 'Head':
    for s in (1, -1): e = (base == 'Eye') & (x * s > 0); r = np.hypot(x - .0425 * s, z - 1.7830); col[e & (r < .0036)] = (.03, .01, .01); col[e & (r > .0098)] = (.36, .16, .14)
print({n: int((mat == i).sum()) for i, n in enumerate(MN) if (mat == i).any()}); M = np.full((N, N), -1, 'i2'); M[own] = mat; np.savez_compressed(P / f'work/{which}_mat.npz', mat=M, names=MN); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); im = np.zeros((N, N, 3)); im[own] = col; Image.fromarray((im[tuple(near)] * 255).clip(0, 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
