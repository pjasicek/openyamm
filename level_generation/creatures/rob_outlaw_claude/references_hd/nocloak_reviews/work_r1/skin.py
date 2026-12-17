from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')

# boxes in 01_front: (name, x0, y0, x1, y1)
BOXES = [
    ('face strip', 480, 150, 550, 175),
    ('upper arm R', 300, 420, 340, 500),
    ('forearm R', 290, 560, 320, 620),
    ('hand R', 300, 720, 330, 760),
    ('upper arm L', 690, 420, 725, 500),
    ('hand L', 690, 730, 720, 770),
]
for tier in ['nocloak_a', 'nocloak_b']:
    img = np.array(Image.open(ROOT / tier / '01_front.png').convert('RGBA')).astype(float)
    print('==', tier)
    for name, x0, y0, x1, y1 in BOXES:
        reg = img[y0:y1, x0:x1]
        m = reg[..., 3] > 250
        rgb = reg[..., :3][m]
        if len(rgb) == 0:
            print(f'  {name}: empty')
            continue
        mean = rgb.mean(axis=0)
        print(f'  {name}: rgb={mean.round(0)} n={len(rgb)}')
