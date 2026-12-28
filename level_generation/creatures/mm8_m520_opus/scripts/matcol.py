"""matcol.py <Body|Head|Trim|Rock>: material of every texel from its part -> work/<set>_mat.npz (mat, names) and work/<set>_flat.png, the plain colours of the paint views."""
import sys
from geo import *
from PIL import Image
from scipy import ndimage
import raster, sets, eyepaint
which = sys.argv[1]; N = 2048; R = raster.load(which, N); own = R['face'] >= 0; base = np.array([x.split('.')[0] for x in sets.NAMES])[R['part'][own]]; pos = R['pos'][own].astype(float)
FLAT = dict(skin=(.68, .52, .33), eye=(.8, .75, .66), hair=(.20, .155, .13), cord=(.36, .22, .12), disc=(.55, .32, .17), rope=(.60, .35, .17), thin=(.60, .35, .17), wrap=(.36, .24, .15), hide=(.27, .17, .11), hidein=(.25, .16, .10), boot=(.30, .19, .12), cuff=(.30, .20, .13), bootin=(.2, .13, .09), sole=(.33, .22, .14), strap=(.42, .28, .17), rock=(.42, .39, .45)); MN = list(FLAT)
mat = np.array([MN.index(sets.MAT.get(b, 'skin')) for b in sets.NAMES_BASE])[R['part'][own]]; col = np.array([FLAT[n] for n in MN])[mat]; e = mat == MN.index('eye')
if e.any(): col[e] = eyepaint.colour(pos[e])
print({n: int((mat == i).sum()) for i, n in enumerate(MN) if (mat == i).any()}); M = np.full((N, N), -1, 'i2'); M[own] = mat; np.savez_compressed(P / f'work/{which}_mat.npz', mat=M, names=MN); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); im = np.zeros((N, N, 3)); im[own] = col; Image.fromarray((im[tuple(near)] * 255).clip(0, 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
