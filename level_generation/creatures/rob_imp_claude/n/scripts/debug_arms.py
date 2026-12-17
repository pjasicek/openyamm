"""Upper-arm texels of the body set (zone 0, |x| > 0.3, in front of the wing roots): class shares, and the final
colour spread (median and p99 of luminance-normalised red/green) to find the orange specks."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'textures'
D = np.load(HERE / 'work/uv_v4_uv.npz')
hy = json.load(open(HERE / 'work/fit_v4.json'))['joints']['Bip01 Head']['world_blender'][1]
fid = np.load(HERE / 'work/imp_fid.npy'); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
c = D['co'][D['tri']].mean(1)
arm = cov & (D['zone'][f0] == 0) & (np.abs(c[f0, 0]) > 0.3) & (c[f0, 1] < hy + 0.08)
lab = np.asarray(Image.open(T / 'imp_material_classes.png').resize(fid.shape[::-1], Image.NEAREST))
fin = np.asarray(Image.open(T / 'imp_basecolor.png').convert('RGB')).astype(float)
raw = np.asarray(Image.open(T / 'imp_raw_graded.png').convert('RGB')).astype(float)
print('arm texels', int(arm.sum()), 'classes', {int(k): int((lab[arm] == k).sum()) for k in np.unique(lab[arm])})
for nm, im in (('raw', raw), ('final', fin)):
    x = im[arm]; L = x.mean(1)
    print(nm, 'lum p50/p99/max', np.percentile(L, [50, 99]).round(1), L.max().round(1),
          'g/r p50/p99', np.percentile(x[:, 1] / np.maximum(x[:, 0], 1), [50, 99]).round(2))
