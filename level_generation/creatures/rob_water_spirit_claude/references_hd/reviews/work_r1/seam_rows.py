import numpy as np
from PIL import Image

# Measure silhouette jumps between consecutive rows near the keep-above line (0.47 * 1024 = 481):
# for each row, left and right silhouette extents of every run; report the largest per-edge jump around y 470-490
# compared with the typical jump elsewhere.
ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def edges(row):
    m = row > 127
    d = np.diff(m.astype(int))
    return np.nonzero(d)[0]


for tier, folder in {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}.items():
    for v in VIEWS:
        al = np.asarray(Image.open(f'{folder}/{v}.png').convert('RGBA'))[..., 3]
        diff = (al[1:].astype(int) > 127) != (al[:-1].astype(int) > 127)
        counts = diff.sum(1)
        win = counts[465:495]
        y = 465 + int(win.argmax())
        base = np.median(counts[300:700])
        print(f'{tier} {v}: max row-change px near 0.47 line = {int(win.max())} at y={y}..{y + 1} '
              f'(median elsewhere {base:.0f})')
