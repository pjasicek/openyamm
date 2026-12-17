"""Pauldron plate texels (fpart 8) by brightness in the final body base colour: how many are dark (paint the neck
left on the plate rims), and a UV-space picture of them (review/plate_dark.png: plate texels grey, dark ones red).
Run in the project folder."""
import numpy as np
from PIL import Image
D = np.load('work/uv_v1_uv.npz')
fid = np.load('work/hd_fid.npy'); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
plate = cov & (D['fpart'][f0] == 8)
rgb = np.asarray(Image.open('textures/hd_basecolor.png').convert('RGB')).astype(float) / 255
v = rgb.max(-1)
dark = plate & (v < 0.35)
print('PLATE texels %d dark %d (%.1f%%)' % (plate.sum(), dark.sum(), 100 * dark.sum() / max(plate.sum(), 1)))
img = np.zeros(plate.shape + (3,), np.uint8); img[plate] = (110, 110, 110); img[dark] = (255, 40, 40)
ys, xs = np.nonzero(plate); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
Image.fromarray(img[y0:y1 + 1, x0:x1 + 1]).save('review/plate_dark.png')
Image.fromarray((rgb[y0:y1 + 1, x0:x1 + 1] * 255).astype(np.uint8)).save('review/plate_paint.png')
print('BOX', y0, y1, x0, x1)
