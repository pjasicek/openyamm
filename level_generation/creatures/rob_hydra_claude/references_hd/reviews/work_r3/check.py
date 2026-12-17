import sys
import os
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

SETS = [
    ('griffin_A', 'rob_griffin_claude/references_hd', 'mm7_m258_claude/references_hd', 'xm1082',
     'rob_griffin_claude/references_hd/reviews/work_r3'),
    ('griffin_C', 'rob_griffin_claude/references_hd/tier_c', 'mm7_m258_claude/references_hd', 'xm1084',
     'rob_griffin_claude/references_hd/reviews/work_r3'),
    ('roc_A', 'rob_roc_claude/references_hd', 'mm8_m552_claude/references_hd', 'xm1193',
     'rob_roc_claude/references_hd/reviews/work_r3'),
    ('roc_C', 'rob_roc_claude/references_hd/tier_c', 'mm8_m552_claude/references_hd', 'xm1195',
     'rob_roc_claude/references_hd/reviews/work_r3'),
    ('hydra_A', 'rob_hydra_claude/references_hd', 'mm7_m266_claude/references_hd', 'xm1088',
     'rob_hydra_claude/references_hd/reviews/work_r3'),
]


def load(p):
    return np.array(Image.open(p).convert('RGBA'))


def main():
    for name, mdir, bdir, xm, wdir in SETS:
        out = os.path.join(ROOT, wdir)
        print('==', name)
        for v in VIEWS:
            m = load(os.path.join(ROOT, mdir, v + '.png'))
            b = load(os.path.join(ROOT, bdir, v + '.png'))
            ma = m[:, :, 3]
            ba = b[:, :, 3]
            mm = ma > 127
            bm = ba > 127
            inter = (mm & bm).sum()
            uni = (mm | bm).sum()
            partial = ((ma > 0) & (ma < 255)).sum()
            under0 = m[:, :, :3][ma == 0].max() if (ma == 0).any() else 0
            border = np.concatenate([ma[0], ma[-1], ma[:, 0], ma[:, -1]])
            # light halo: edge pixels (opaque with a transparent neighbour) that are near-white
            er = mm & ~(np.roll(mm, 1, 0) & np.roll(mm, -1, 0) & np.roll(mm, 1, 1) & np.roll(mm, -1, 1))
            rgb = m[:, :, :3].astype(int)
            light = (rgb.min(axis=2) > 200) & er
            # base-only and master-only pixels
            only_b = (bm & ~mm).sum()
            only_m = (mm & ~bm).sum()
            print(f'{v}: size {m.shape[1]}x{m.shape[0]} IoU {inter / uni:.4f} onlyBase {only_b} onlyMaster {only_m} '
                  f'partialA {partial} rgbUnderA0max {under0} borderAlphaMax {border.max()} '
                  f'edgePx {er.sum()} lightEdge {light.sum()}')
            # diff image: red = base only, green = master only
            d = np.zeros((m.shape[0], m.shape[1], 3), np.uint8)
            d[bm & mm] = (90, 90, 90)
            d[bm & ~mm] = (255, 0, 0)
            d[mm & ~bm] = (0, 255, 0)
            Image.fromarray(d).save(os.path.join(out, f'{name}_{v}_diff.png'))
            # side by side base | master on grey
            g = np.full((b.shape[0], b.shape[1] * 2, 3), 128, np.uint8)
            for i, im in enumerate((b, m)):
                a = im[:, :, 3:4].astype(float) / 255
                g[:, i * b.shape[1]:(i + 1) * b.shape[1]] = (im[:, :, :3] * a + 128 * (1 - a)).astype(np.uint8)
            Image.fromarray(g).save(os.path.join(out, f'{name}_{v}_pair.png'))


main()
