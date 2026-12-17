import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for tier, folder in {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}.items():
    for v in VIEWS:
        a = np.asarray(Image.open(f'{folder}/{v}.png').convert('RGBA')).astype(int)
        z = a[..., 3] == 0
        hidden = (a[..., :3].sum(-1) > 30) & z
        print(tier, v, 'alpha0 px with RGB:', int(hidden.sum()))
