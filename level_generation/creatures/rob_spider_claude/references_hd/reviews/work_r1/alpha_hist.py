from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd')
for name in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(ROOT / f'{name}.png'))[..., 3]
    hist = np.bincount(a.ravel(), minlength=256)
    print(name, 'max', a.max(), 'a>=250', int((a >= 250).sum()), 'a 128-249', int(((a >= 128) & (a < 250)).sum()),
          'a 9-127', int(((a > 8) & (a < 128)).sum()), 'a 1-8', int(((a > 0) & (a <= 8)).sum()))
