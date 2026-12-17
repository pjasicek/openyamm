import numpy as np
from PIL import Image
from scipy import ndimage

NEW = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hound_claude/references_hd/'


def m(p):
    return np.array(Image.open(p).convert('RGBA'))[..., 3] > 127


REGIONS = {
    '01_front.png': [('horns y<130', (0, 130, 0, 1536)), ('ears+head 100-300', (100, 300, 0, 1536)),
                     ('tail 520-730 x720-820', (520, 730, 720, 820))],
    '00_three_quarter.png': [('horns y<150', (0, 150, 0, 600)), ('tail x>1100', (380, 620, 1100, 1536)),
                             ('mouth', (300, 430, 60, 300))],
    '03_left.png': [('horns', (60, 200, 150, 450)), ('tail x>1150', (380, 620, 1150, 1536))],
    '04_right.png': [('horns', (100, 230, 1100, 1536)), ('tail x<400', (380, 620, 0, 400))],
    '02_back.png': [('horns', (0, 110, 600, 950)), ('tail', (450, 940, 700, 840))],
}
for v, regs in REGIONS.items():
    a, b = m(NEW + v), m(BASE + v)
    for name, (y0, y1, x0, x1) in regs:
        aa, bb = a[y0:y1, x0:x1], b[y0:y1, x0:x1]
        iou = (aa & bb).sum() / max(1, (aa | bb).sum())
        # mean distance of base-only pixels to new mask, and of new-only to base
        dn = ndimage.distance_transform_edt(~aa)
        db = ndimage.distance_transform_edt(~bb)
        bo = bb & ~aa
        no = aa & ~bb
        print(f'{v:22s} {name:24s} IoU {iou:.3f}  base-only px {bo.sum():6d} max {dn[bo].max() if bo.any() else 0:.0f}'
              f'  new-only px {no.sum():6d} max {db[no].max() if no.any() else 0:.0f}')
