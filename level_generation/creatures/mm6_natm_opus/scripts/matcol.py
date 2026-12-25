"""matcol.py <Body|Head|Gear>: material of every texel from its part and rest place -> work/<set>_mat.npz and work/<set>_flat.png, the plain colours of the paint views. The head wears the accepted model's own face colours, laid over from the front and from the nearest place."""
import sys
from geo import *
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree as Tree1
import raster, sets
which = sys.argv[1]; N = 2048; R = raster.load(which, N); own = R['face'] >= 0; q = np.load(P / f'work/frozen/geo_{which}.npz'); part = R['part'][own]; pos = R['pos'][own].astype(float); nor = R['nor'][own].astype(float); nm = np.array(sets.NAMES)[part]; base = np.array([x.split('.')[0] for x in nm]); x, y, z = pos.T; ax = np.abs(x)
MN = ['skin', 'lip', 'brow', 'eye', 'wrap', 'cape', 'under', 'collar', 'bone', 'cord', 'fur', 'hipcord', 'bead', 'dark', 'edge', 'band', 'bandy', 'tcord', 'tfeather', 'shaft', 'winding', 'point', 'hide', 'inside', 'rim', 'strap']; mat = np.zeros(len(x), int); put = lambda k, n: mat.__setitem__(k, MN.index(n))
for b, n in dict(Eye='eye', Cape='cape', CapeUnder='under', Collar='collar', Necklace='bone', NecklaceCord='cord', HipFur='fur', Legging='fur', HipCord='hipcord', HipBead='bead', LoinF='dark', LoinB='dark', ArmBand='band', TasselA='tcord', TasselB='tcord').items(): put(base == b, n)
for i, n in enumerate(sets.NAMES):
    if n.endswith('.feather'): put(part == i, 'tfeather')
    if n.startswith('Spear.'): put(part == i, 'winding' if 'Winding' in n else n.split('.')[1].lower())
    if n.startswith('Buckler.'): put(part == i, dict(Face='hide', Inside='inside', Rim='rim', Strap0='strap', Strap1='strap')[n.split('.')[1]])
if which == 'Body':
    k = np.isin(base, ('Torso', 'Leg')) & (z < np.where(y < 0, .887, .93)) & (z > .72) & (ax < .075) & (z > .80) & (ax < .030 + .55 * np.maximum(z - .80, 0)); put(k, 'wrap'); lo = np.isin(base, ('LoinF', 'LoinB')); e = lo & ((ax > .074 + .02 * ss(.9, .3, z)) | ((y < 0) & (x > .050 - .03 * np.sin(5 * z))) | (z < .325 + .012 * np.sin(40 * x)) | ((((x / .055) ** 2 + ((z - .40) / .055) ** 2) < 1) & (y > 0))); put(e, 'edge'); a = base == 'ArmBand'; put(a & (np.sin(150 * z + 60 * x) > .55), 'bandy')
C = np.array([[.40, .235, .15], [.40, .20, .15], [.10, .06, .045], [.75, .70, .62], [.09, .10, .08], [.66, .64, .67], [.07, .065, .06], [.64, .61, .60], [.72, .66, .52], [.22, .17, .11], [.66, .60, .45], [.10, .08, .06], [.75, .70, .58], [.075, .085, .065], [.24, .36, .11], [.22, .33, .10], [.55, .47, .12], [.16, .12, .08], [.14, .11, .09], [.36, .23, .10], [.24, .36, .12], [.70, .70, .74], [.52, .41, .20], [.04, .04, .035], [.22, .34, .11], [.74, .52, .13]])
col = C[mat].copy()
if which == 'Head':
    import oldtex; oldtex.GAIN = 1.; T = Tree(oldtex.OV, oldtex.OF); d, i, p, _, _ = T.near(pos); a = oldtex.paint(p, i, None); t, j, _ = T.ray(np.c_[x, np.full(len(x), -.5), z], np.array([0, 1., 0]), 1.); ok = np.isfinite(t) & (np.abs(-.5 + t - y) < .02); f = oldtex.paint(np.c_[x, -.5 + np.where(ok, t, 0), z], np.where(ok, j, 0), None); w = (ss(.15, .55, -nor[:, 1]) * ok * (y < -.03))[:, None]; col = a * (1 - w) + f * w; bad = (d > .02) & ~ok | (col.max(1) - col.min(1) < .12) | (z < 1.44); good = ~bad & (base == 'Head'); med = np.median(col[good], 0); print('accepted skin, median', (med * 255).round(), 'odd texels', round(float(bad.mean()), 3)); bad |= (z < 1.475) & (np.abs(col / med - 1).max(1) > .22); near = Tree1(np.c_[x, y, z][bad]).query(np.c_[x, y, z], distance_upper_bound=.004)[0] if bad.any() else np.full(len(x), np.inf); bad |= np.isfinite(near) & (z < 1.48); bad &= base == 'Head'; col[bad] = med
    lm = (ax < .026) & (np.abs(z - 1.519) < .014) & (y < -.10); put((base == 'Head') & lm, 'lip'); e = base == 'Eye'; r = np.hypot(ax - .0302, z - 1.5825); col[e] = (.62, .55, .48); col[e & (r < .0056)] = (.17, .09, .05); col[e & (r < .0024)] = (.02, .02, .02)
print({n: int((mat == i).sum()) for i, n in enumerate(MN) if (mat == i).any()}); M = np.full((N, N), -1, 'i2'); M[own] = mat; np.savez_compressed(P / f'work/{which}_mat.npz', mat=M, names=MN); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); im = np.zeros((N, N, 3)); im[own] = col; Image.fromarray((im[tuple(near)] * 255).clip(0, 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
