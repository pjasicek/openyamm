import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': '', 'B': 'tier_b/', 'C': 'tier_c/'}
for t, sub in TIERS.items():
    for v in VIEWS:
        al = np.array(Image.open(ROOT + sub + v + '.png').convert('RGBA'))[..., 3]
        vals, cnt = np.unique(al[al > 200], return_counts=True)
        top = sorted(zip(cnt.tolist(), vals.tolist()), reverse=True)[:4]
        # faint specks far from body
        print(t, v, 'top solid alpha values (count,val):', top)
