from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd')
W = HD / 'reviews' / 'work_r3'
a = np.array(Image.open(HD / '00_three_quarter.png').convert('RGBA')).astype(int)
c = np.array(Image.open(HD / 'tier_c' / '00_three_quarter.png').convert('RGBA')).astype(int)

# tier A abdomen: purple pixels (R and B above G) plus cream pattern, inside the abdomen box, closed
box = (slice(170, 470), slice(500, 860))
ra = a[box]
purple = (ra[..., 3] > 128) & (ra[..., 0] - ra[..., 1] > 15) & (ra[..., 2] - ra[..., 1] > 15)
# fill: close and fill holes so cream spots inside the purple pattern count
ma = ndimage.binary_closing(purple, iterations=8)
ma = ndimage.binary_fill_holes(ma)
ma = ndimage.binary_opening(ma, iterations=3)
lab, n = ndimage.label(ma)
sizes = ndimage.sum(ma, lab, range(1, n + 1))
ma = lab == (np.argmax(sizes) + 1)

# tier C hair: textured grey pixels (local std high) in the same box
rc = c[box]
lum = rc[..., :3].mean(axis=2)
sat = rc[..., :3].max(axis=2) - rc[..., :3].min(axis=2)
std = ndimage.generic_filter(lum, np.std, size=5)
hair = (rc[..., 3] > 128) & (sat < 30) & (std > 14) & (lum > 45)
mc = ndimage.binary_closing(hair, iterations=6)
mc = ndimage.binary_fill_holes(mc)
mc = ndimage.binary_opening(mc, iterations=4)
lab, n = ndimage.label(mc)
sizes = ndimage.sum(mc, lab, range(1, n + 1))
mc = lab == (np.argmax(sizes) + 1)


def bbox(m):
    ys, xs = np.nonzero(m)
    return (xs.min() + 500, xs.max() + 500, ys.min() + 170, ys.max() + 170)


inter = (ma & mc).sum()
union = (ma | mc).sum()
print('A abdomen px', ma.sum(), 'bbox', bbox(ma))
print('C hair px', mc.sum(), 'bbox', bbox(mc))
print('IoU %.3f  C outside A %.3f of C  A uncovered %.3f of A' % (inter / union, (mc & ~ma).sum() / mc.sum(),
                                                                  (ma & ~mc).sum() / ma.sum()))
ca = ndimage.center_of_mass(ma)
cc = ndimage.center_of_mass(mc)
print('centroid A (x,y) %.0f,%.0f  C %.0f,%.0f' % (ca[1] + 500, ca[0] + 170, cc[1] + 500, cc[0] + 170))

# overlay picture: tier C crop with A's abdomen edge in green and C's hair edge in cyan
crop = c[box][..., :3].copy()
al = c[box][..., 3:4] / 255.0
crop = (crop * al + np.array([255, 0, 255]) * (1 - al)).astype(np.uint8)
ea = ma ^ ndimage.binary_erosion(ma, iterations=2)
ec = mc ^ ndimage.binary_erosion(mc, iterations=2)
crop[ea] = (0, 255, 0)
crop[ec] = (0, 255, 255)
img = Image.fromarray(crop)
img = img.resize((img.width * 2, img.height * 2), Image.NEAREST)
img.save(W / 'tierc_abdomen_overlay.png')
crop_a = a[box][..., :3].copy()
ala = a[box][..., 3:4] / 255.0
crop_a = (crop_a * ala + np.array([255, 0, 255]) * (1 - ala)).astype(np.uint8)
crop_a[ea] = (0, 255, 0)
crop_a[ec] = (0, 255, 255)
img = Image.fromarray(crop_a)
img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(W / 'tierA_abdomen_overlay.png')
