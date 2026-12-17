"""Where the molten region (region mask G) lies outside the pauldron plates (fpart 8): review/molten_outside.png
(UV space, 1K: plates grey, molten outside plates red, body coverage dark) and per-zone texel counts. Run in the
project folder."""
import numpy as np
from PIL import Image
D = np.load('work/uv_v1_uv.npz')
fid = np.load('work/hd_fid.npy'); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
plate = cov & (D['fpart'][f0] == 8)
mask = np.asarray(Image.open('textures/hd_region_mask.png').convert('RGB').resize((2048, 2048), Image.NEAREST)).astype(float) / 255
mw = mask[..., 1] > 0.5
out = cov & mw & ~plate
print('MOLTEN texels %d, on plates %d, outside %d' % ((cov & mw).sum(), (cov & mw & plate).sum(), out.sum()))
for z in np.unique(D['zone']):
    print(' zone %d outside %d' % (z, (out & (D['zone'][f0] == z)).sum()))
fp = D['fpart'][f0]
for p in np.unique(fp[out]):
    print(' fpart %d outside %d' % (p, (out & (fp == p)).sum()))
img = np.zeros((2048, 2048, 3), np.uint8); img[cov] = (40, 40, 40); img[plate] = (120, 120, 120); img[out] = (255, 40, 40)
Image.fromarray(img).resize((1024, 1024), Image.NEAREST).save('review/molten_outside.png')
