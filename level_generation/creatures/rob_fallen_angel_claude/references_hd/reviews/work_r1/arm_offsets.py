import numpy as np
from PIL import Image
from scipy import ndimage

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/'
WORK = HD + 'reviews/work_r1/'
# boxes (x0, y0, x1, y1) for regions that must stay on the base outline (arms, hands, wings), per view
BOXES = {
    '00_three_quarter': {'arm_img_left': (470, 380, 640, 620), 'arm_img_right': (840, 380, 960, 630),
                         'wings': (100, 40, 1460, 330)},
    '01_front': {'arm_img_left': (490, 380, 640, 620), 'arm_img_right': (890, 380, 1040, 620),
                 'wings': (20, 20, 1520, 330)},
    '02_back': {'arm_img_left': (500, 380, 660, 640), 'arm_img_right': (870, 380, 1030, 640),
                'wings': (20, 20, 1520, 330)},
    '03_left': {'arm': (720, 400, 850, 640), 'wings': (770, 40, 1420, 400)},
    '04_right': {'arm': (700, 380, 800, 640), 'wings': (270, 40, 760, 380)},
}
for v, boxes in BOXES.items():
    n = np.array(Image.open(HD + v + '.png').convert('RGBA'))[..., 3] > 127
    b = np.array(Image.open(BASE + v + '.png').convert('RGBA'))[..., 3] > 127
    dn = ndimage.distance_transform_edt(~n)  # distance to new mask
    db = ndimage.distance_transform_edt(~b)  # distance to base mask
    for name, (x0, y0, x1, y1) in boxes.items():
        sl = (slice(y0, y1), slice(x0, x1))
        out = (n & ~b)[sl]
        inn = (b & ~n)[sl]
        o = db[sl][out]
        i = dn[sl][inn]
        po = np.percentile(o, [95, 100]) if o.size else [0, 0]
        pi = np.percentile(i, [95, 100]) if i.size else [0, 0]
        iou = (n & b)[sl].sum() / max(1, (n | b)[sl].sum())
        print(f'{v:17s} {name:14s} iou {iou:.3f}  new-outside px {out.sum():6d} p95/max {po[0]:.0f}/{po[1]:.0f}  '
              f'base-uncovered px {inn.sum():6d} p95/max {pi[0]:.0f}/{pi[1]:.0f}')
