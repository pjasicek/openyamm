"""Tip 16: share of texels no painted view sees well, and a map for view.sh tier `w`: green seen, red weak (under .35), blue = linings and plugs that take a material by rule."""
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
from fams import FAM
P = raster.P; names = [FAM(str(x)) for x in np.load(P / 'work/rig.npz')['parts']]; base = np.array(names)
for which, stem, S in (('Body', 'lch', 2048), ('Head', 'lch_head', 1024)):
    R = raster.load(which, 2048); own = R['part'] >= 0; best = np.load(P / f'work/repaint/paint_{which}.npz')['best']; f = np.where(own, base[R['part']], ''); rule = np.isin(f, ('ClothIn', 'SleeveIn', 'Niche', 'Inner', 'Rib', 'Lip', 'PlugBoot', 'PlugBracer', 'PlugBelt', 'PlugNeck'))
    im = np.where((best > .35)[..., None], [40, 150, 60], [220, 30, 30]).astype('u1'); im[rule] = [50, 80, 200]; near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); Image.fromarray(im[tuple(near)]).resize((S, S), 0).save(P / f'work/maps/tier_{stem}_lch_w.png')
    print(which, {str(n): round(float((best[own & (f == n)] < .35).mean()), 2) for n in np.unique(f[own & ~rule])})
