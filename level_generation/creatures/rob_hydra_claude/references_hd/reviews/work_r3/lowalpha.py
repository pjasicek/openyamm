import os
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
DIRS = ['mm7_m258_claude/references_hd', 'rob_griffin_claude/references_hd', 'rob_griffin_claude/references_hd/tier_c',
        'mm8_m552_claude/references_hd', 'rob_roc_claude/references_hd', 'rob_roc_claude/references_hd/tier_c',
        'mm7_m266_claude/references_hd', 'rob_hydra_claude/references_hd']
for d in DIRS:
    for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
        im = np.array(Image.open(os.path.join(ROOT, d, v + '.png')).convert('RGBA')).astype(int)
        a = im[:, :, 3]
        low = (a > 0) & (a <= 16)
        lit = low & (im[:, :, :3].max(axis=2) > 40)
        hist = [int(((a > lo) & (a <= hi)).sum()) for lo, hi in ((0, 2), (2, 16), (16, 128), (128, 254))]
        print(d, v, 'alpha(0,2],(2,16],(16,128],(128,254]:', hist, 'low-alpha px with visible RGB', int(lit.sum()),
              'max alpha among those', int(a[lit].max()) if lit.any() else 0)
