"""matcol.py <Body|Head>: material of every texel from its part and rest place -> work/<set>_mat.npz (mat, names, grey, pale) and work/<set>_flat.png, the plain colours of the paint views."""
import sys
from geo import *
from PIL import Image
from scipy import ndimage
import raster, sets
from zones import zones, ss
which = sys.argv[1]; N = 2048; R = raster.load(which, N); own = R['face'] >= 0; part = R['part'][own]; pos = R['pos'][own].astype(float); nor = R['nor'][own].astype(float); nm = np.array(sets.NAMES)[part]; base = np.array([x.split('.')[0].rstrip('0123456789') for x in nm]); x, y, z = pos.T; ax = np.abs(x)
MN = ['skin', 'eye', 'teeth', 'mouth', 'bone', 'beard']; mat = np.zeros(len(x), int); put = lambda k, n: mat.__setitem__(k, MN.index(n))
put(base == 'Eye', 'eye'); put(np.isin(base, ('TeethU', 'TeethL')), 'teeth'); put(np.isin(base, ('GumU', 'GumL')), 'mouth'); put(base == 'Goatee', 'beard'); put(np.isin(base, ('SideHorn', 'CrownHorn', 'BrowHorn', 'Tusk', 'ShoulderSpike', 'Spine', 'ElbowSpike', 'Claw', 'ToeClaw', 'HeelSpur')), 'bone')
g, q = zones(pos, nor, nm); m = mat == 0; g[~m] = 0; q[~m] = 0
if which == 'Head':      # the bag of the mouth behind the lips
    bag = np.isin(np.load(P / 'work/frozen/geo_Head.npz')['fid'][R['face'][own]], np.load(P / 'work/frozen/bag_fid.npy')); put(bag & (base == 'Head') & (ax < .058) & (z > np.where(y < -.10, 1.43, 1.452)) & (z < 1.535) & (y < -.04), 'mouth'); g[mat == 3] = 0; q[mat == 3] = 0
C = np.array([[.20, .52, .27], [.95, .74, .06], [.80, .76, .62], [.11, .035, .035], [.74, .66, .48], [.76, .71, .58]]); col = C[mat].copy(); m = mat == 0; col[m] = col[m] * (1 - g[m] - q[m])[:, None] + np.array([.42, .56, .40]) * g[m][:, None] + np.array([.84, .85, .80]) * q[m][:, None]
print({n: int((mat == i).sum()) for i, n in enumerate(MN) if (mat == i).any()}, 'grey', round(float(g.mean()), 3), 'pale', round(float(q.mean()), 3)); M = np.full((N, N), -1, 'i2'); M[own] = mat; Z = np.zeros((2, N, N), 'f4'); Z[0][own] = g; Z[1][own] = q; np.savez_compressed(P / f'work/{which}_mat.npz', mat=M, names=MN, grey=Z[0], pale=Z[1]); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); im = np.zeros((N, N, 3)); im[own] = col; Image.fromarray((im[tuple(near)] * 255).clip(0, 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
