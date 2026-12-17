from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd')
for name in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(ROOT / f'{name}.png'))[..., 3] >= 128
    print('==', name)
    for y in range(560, 1000, 40):
        row = a[y]
        runs = []
        x = 0
        w = row.size
        while x < w:
            if row[x]:
                s = x
                while x < w and row[x]:
                    x += 1
                runs.append((s, x - 1))
            x += 1
        print(' y%4d n=%2d %s' % (y, len(runs), ' '.join('%d-%d' % r for r in runs)))
