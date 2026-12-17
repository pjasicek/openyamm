import numpy as np
from PIL import Image
from scipy import ndimage

# Holes: base-solid pixels that are empty in the tier and enclosed between tier body parts on the same row
# (gaps between arm and torso), above the keep line. Reports the largest such hole per view and its max row width.
ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m282_claude/references_hd'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for v in VIEWS:
    bm = np.asarray(Image.open(f'{BASE}/{v}.png').convert('RGBA'))[..., 3] > 127
    for tier, folder in {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}.items():
        m = np.asarray(Image.open(f'{folder}/{v}.png').convert('RGBA'))[..., 3] > 127
        hole = bm & ~m
        # enclosed horizontally: tier solid somewhere left and right on the same row within 120 px
        enclosed = np.zeros_like(hole)
        ys, xs = np.nonzero(hole)
        for y, x in zip(ys, xs):
            if y < 300 or y > 490:
                continue
            left = m[y, max(0, x - 120):x].any()
            right = m[y, x + 1:x + 121].any()
            enclosed[y, x] = left and right
        lab, n = ndimage.label(enclosed)
        best = (0, 0, None)
        for i in range(1, n + 1):
            comp = lab == i
            size = int(comp.sum())
            if size > best[0]:
                width = int(comp.sum(1).max())
                yy, xx = np.nonzero(comp)
                best = (size, width, (int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())))
        print(f'{v} {tier}: largest enclosed hole {best[0]} px, max width {best[1]} px, box {best[2]}')
