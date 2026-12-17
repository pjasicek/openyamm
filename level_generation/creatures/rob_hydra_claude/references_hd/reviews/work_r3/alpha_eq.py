import os
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
PAIRS = [
    ('rob_griffin_claude/references_hd', 'mm7_m258_claude/references_hd'),
    ('rob_griffin_claude/references_hd/tier_c', 'mm7_m258_claude/references_hd'),
    ('rob_roc_claude/references_hd', 'mm8_m552_claude/references_hd'),
    ('rob_roc_claude/references_hd/tier_c', 'mm8_m552_claude/references_hd'),
    ('rob_hydra_claude/references_hd', 'mm7_m266_claude/references_hd'),
]
for m, b in PAIRS:
    for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
        ma = np.array(Image.open(os.path.join(ROOT, m, v + '.png')).convert('RGBA'))[:, :, 3]
        ba = np.array(Image.open(os.path.join(ROOT, b, v + '.png')).convert('RGBA'))[:, :, 3]
        mid = ((ba > 10) & (ba < 245)).sum()
        print(m.split('/')[0], m.endswith('tier_c'), v, 'alpha identical' if (ma == ba).all() else
              f'alpha differs max {np.abs(ma.astype(int) - ba).max()}', 'base mid-alpha px', mid)
