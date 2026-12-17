import numpy as np
from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r2/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
H = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
jobs = [
    ('04_right', (820, 330, 1080, 590)),
    ('04_right', (400, 130, 660, 390)),
    ('03_left', (330, 170, 590, 430)),
    ('02_back', (400, 800, 660, 1060)),
    ('02_back', (500, 900, 760, 1160)),
    ('02_back', (760, 760, 960, 960)),
]
rows = []
for v, box in jobs:
    tiles = []
    for p in (BASE + v + '.png', H + v + '.png', H + 'tier_c/' + v + '.png'):
        im = Image.open(p).convert('RGBA')
        bg = Image.new('RGBA', im.size, (40, 40, 60, 255))
        bg.alpha_composite(im)
        t = bg.convert('RGB').crop(box).resize((260, 260), Image.NEAREST)
        tiles.append(np.asarray(t))
    rows.append(np.concatenate(tiles, axis=1))
Image.fromarray(np.concatenate(rows[:3], axis=0)).save(W + 'zoom1.png')
Image.fromarray(np.concatenate(rows[3:], axis=0)).save(W + 'zoom2.png')
