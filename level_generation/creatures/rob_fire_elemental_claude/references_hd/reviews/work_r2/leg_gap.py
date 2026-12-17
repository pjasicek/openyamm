import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd'
for v in ['01_front', '02_back', '00_three_quarter']:
    al = np.array(Image.open(f'{ROOT}/{v}.png').convert('RGBA'))[..., 3]
    out = []
    for y in range(900, 1480, 20):
        row = al[y] >= 128
        xs = np.nonzero(row)[0]
        if not len(xs):
            continue
        seg = row[xs.min():xs.max() + 1]
        gaps = []
        run = 0
        for val in seg:
            if not val:
                run += 1
            elif run:
                gaps.append(run)
                run = 0
        out.append((y, int(xs.max() - xs.min()), max(gaps) if gaps else 0))
    print(v, out)
