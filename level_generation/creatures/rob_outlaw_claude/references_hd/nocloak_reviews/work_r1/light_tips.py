from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
WORK = ROOT / 'nocloak_reviews' / 'work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

# light opaque pixels (luma > 170, low saturation) above the shoulder line (y < 420): the jagged tips
for view in VIEWS:
    for tier in ['nocloak_base', 'nocloak_a', 'nocloak_b']:
        img = np.array(Image.open(ROOT / tier / f'{view}.png').convert('RGBA')).astype(int)
        a = img[..., 3]
        rgb = img[..., :3]
        luma = rgb @ np.array([0.299, 0.587, 0.114])
        sat = rgb.max(axis=2) - rgb.min(axis=2)
        m = (a > 200) & (luma > 170) & (sat < 40)
        m[420:, :] = False
        ys, xs = np.nonzero(m)
        box = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
        print(f'{view} {tier}: light px above y420 = {m.sum()} box={box}')
        if tier != 'nocloak_base':
            vis = np.zeros((*m.shape, 3), np.uint8)
            vis[a > 127] = (90, 90, 90)
            vis[m] = (255, 0, 0)
            Image.fromarray(vis[0:460, 250:780]).save(WORK / f'tips_{view}_{tier[-1]}.png')
