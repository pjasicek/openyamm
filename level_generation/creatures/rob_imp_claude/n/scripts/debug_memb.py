"""Membrane-class texels of the final body set by face zone (0 upper body, 1 legs, 2 tail, 3 hands, 4 wing bones)
and by |x| of the face centroid, to see where orange speckles on the skin come from."""
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
D = np.load(HERE / 'work/uv_v4_uv.npz')
fid = np.load(HERE / 'work/imp_fid.npy'); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
lab = np.asarray(Image.open(HERE / 'textures/imp_material_classes.png').resize(fid.shape[::-1], Image.NEAREST))
zone = D['zone'][f0]; cx = np.abs(D['co'][D['tri']].mean(1)[:, 0])[f0]
m = cov & (lab == 3)
for z in range(5):
    mz = m & (zone == z)
    print('zone', z, 'membrane texels %d (%.1f %% of zone)' % (mz.sum(), 100 * mz.sum() / max((cov & (zone == z)).sum(), 1)),
          '|x| p10/p50/p90', np.round(np.percentile(cx[mz], [10, 50, 90]), 2) if mz.any() else '')
