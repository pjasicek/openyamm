import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
WORK = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212/work_r2/'

for v in ['01_front', '02_back', '03_left', '04_right']:
    b = np.array(Image.open(BASE + v + '.png').convert('RGBA'))
    print(v, 'base', b.shape, 'alpha uniq', len(np.unique(b[..., 3])))
    bm = b[..., 3] > 127
    for name, d in (('A', A), ('C', C)):
        im = Image.open(d + v + '.png')
        p = np.array(im.convert('RGBA'))
        pm = p[..., 3] > 127
        outside = (pm & ~bm).sum()
        holes = (bm & ~pm).sum()
        part = ((p[..., 3] > 0) & (p[..., 3] < 255)).sum()
        bpart = ((b[..., 3] > 0) & (b[..., 3] < 255)).sum()
        # dark/transparent-ish interior holes: opaque but black pixels within base
        rgb = p[..., :3].astype(int)
        nearblack = (bm & pm & (rgb.sum(-1) < 30)).sum()
        print(f'  {name} mode={im.mode} size={im.size} outside={outside} holes={holes} '
              f'partial={part} basepartial={bpart} nearblack_in={nearblack} '
              f'alpha_eq={(p[...,3]==b[...,3]).mean():.5f}')
        diff = np.zeros(b.shape[:2] + (3,), np.uint8)
        diff[bm & pm] = (90, 90, 90)
        diff[pm & ~bm] = (255, 0, 0)
        diff[bm & ~pm] = (0, 255, 255)
        Image.fromarray(diff).save(WORK + f'alphadiff_{name}_{v}.png')
