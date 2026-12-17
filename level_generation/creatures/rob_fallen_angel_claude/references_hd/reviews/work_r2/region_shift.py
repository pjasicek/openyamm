"""Per-region alpha IoU and best integer shift (new vs base) for boxes that should match the base."""
import numpy as np
from PIL import Image

NEW = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/'

BOXES = {
    '00_three_quarter': {'wingL': (100, 40, 620, 440), 'wingR': (840, 40, 1460, 470),
                         'armL': (480, 380, 620, 620), 'armR': (840, 380, 960, 630),
                         'feet': (530, 880, 930, 990)},
    '01_front': {'wingL': (20, 20, 650, 470), 'wingR': (880, 20, 1520, 470),
                 'armL': (490, 380, 640, 630), 'armR': (900, 380, 1050, 630), 'feet': (550, 900, 990, 1000)},
    '02_back': {'wingL': (20, 10, 660, 470), 'wingR': (870, 10, 1520, 470),
                'armL': (500, 380, 660, 640), 'armR': (870, 380, 1030, 640), 'feet': (540, 900, 1000, 1000)},
    '03_left': {'all_top': (0, 0, 1536, 560), 'feet': (0, 860, 1536, 1024)},
    '04_right': {'all_top': (0, 0, 1536, 560), 'feet': (0, 860, 1536, 1024)},
}


def mask(path):
    return np.array(Image.open(path).convert('RGBA'))[..., 3] >= 128


for v, boxes in BOXES.items():
    n = mask(NEW + v + '.png')
    b = mask(BASE + v + '.png')
    for name, (x0, y0, x1, y1) in boxes.items():
        nb = n[y0:y1, x0:x1]
        bb = b[y0:y1, x0:x1]
        iou0 = (nb & bb).sum() / max(1, (nb | bb).sum())
        best = (iou0, 0, 0)
        for dy in range(-20, 21, 2):
            for dx in range(-24, 25, 2):
                sh = np.roll(np.roll(n, dy, 0), dx, 1)[y0:y1, x0:x1]
                iou = (sh & bb).sum() / max(1, (sh | bb).sum())
                if iou > best[0]:
                    best = (iou, dx, dy)
        print(f'{v:18s} {name:8s} IoU {iou0:.3f}  best {best[0]:.3f} at dx {best[1]} dy {best[2]}'
              f'  area new/base {nb.sum()}/{bb.sum()}')
