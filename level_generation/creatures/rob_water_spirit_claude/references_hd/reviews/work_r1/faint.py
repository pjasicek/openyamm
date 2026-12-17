import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd'
OUT = ROOT + '/reviews/work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for tier, folder in {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}.items():
    for v in VIEWS:
        a = np.asarray(Image.open(f'{folder}/{v}.png').convert('RGBA'))
        al = a[..., 3].astype(int)
        solid = al > 127
        near = ndimage.binary_dilation(solid, iterations=4)
        faint = (al > 0) & ~near
        print(tier, v, 'alpha>0 beyond 4px of body:', int(faint.sum()), 'max alpha there:', int(al[faint].max()) if faint.any() else 0,
              ' >32 there:', int(((al > 32) & ~near).sum()))
        # alpha-amplified view: show any alpha>0 as white on black
        vis = np.zeros(al.shape + (3,), np.uint8)
        vis[al > 0] = (90, 90, 90)
        vis[al > 32] = (180, 180, 180)
        vis[solid] = (255, 255, 255)
        vis[faint & (al > 32)] = (255, 0, 0)
        Image.fromarray(vis).save(f'{OUT}/{tier}_{v}_alphamap.png')
