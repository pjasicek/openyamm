from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
tiers = {'A': ROOT, 'B': ROOT / 'tier_b', 'C': ROOT / 'tier_c'}


def mask(t, v):
    return np.array(Image.open(tiers[t] / f'{v}.png').convert('RGBA'))[:, :, 3] > 128


for v in ('03_left', '04_right', '01_front', '02_back'):
    ma = mask('A', v)
    for t in ('B', 'C'):
        mt = mask(t, v)
        out = []
        for y in range(150, 1500, 75):
            xa = np.nonzero(ma[y])[0]
            xt = np.nonzero(mt[y])[0]
            if len(xa) == 0 or len(xt) == 0:
                out.append(f'{y}:-')
                continue
            out.append(f'{y}:{xt.min()-xa.min():+d}/{xt.max()-xa.max():+d}')
        print(v, t, ' '.join(out))
