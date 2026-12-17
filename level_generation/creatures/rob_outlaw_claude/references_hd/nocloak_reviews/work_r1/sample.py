import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
view = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
step = int(sys.argv[6]) if len(sys.argv) > 6 else 6
for tier in ['nocloak_base', 'nocloak_a', 'nocloak_b']:
    img = np.array(Image.open(ROOT / tier / f'{view}.png').convert('RGBA'))
    print('==', tier)
    for y in range(y0, y1, step):
        row = []
        for x in range(x0, x1, step):
            r, g, b, a = img[y, x]
            row.append('  .   ' if a == 0 else f'{(int(r) + int(g) + int(b)) // 3:3d}/{a // 26}')
        print(f'{y:4d} ' + ' '.join(row))
