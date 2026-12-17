import sys
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd/'
WORK = ROOT + 'reviews/work_r3/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': '', 'B': 'tier_b/', 'C': 'tier_c/'}


def load(t, v):
    return np.array(Image.open(ROOT + TIERS[t] + v + '.png').convert('RGBA'))


for v in VIEWS:
    masks = {}
    for t in TIERS:
        a = load(t, v)
        al = a[..., 3]
        m = al > 127
        masks[t] = m
        ys, xs = np.nonzero(al > 0)
        part = ((al > 0) & (al < 255)).sum()
        # RGB under alpha 0
        rgb0 = a[al == 0][:, :3]
        nz = (rgb0.max(axis=1) > 0).sum() if len(rgb0) else 0
        # light halo: bright partial-alpha pixels
        edge = (al > 0) & (al < 200)
        lum = a[..., :3].mean(axis=2)
        halo = (edge & (lum > 200)).sum()
        # detached specks: count connected components
        from scipy import ndimage
        lab, n = ndimage.label(al > 0)
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1)) if n else []
        small = int((np.array(sizes) < 200).sum()) if n else 0
        print(f'{v} {t}: bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} partial={part} '
              f'rgb_under_a0={nz} brightEdge={halo} comps={n} small<200={small} '
              f'alphaLevels={len(np.unique(al))}')
    for t in ('B', 'C'):
        inter = (masks['A'] & masks[t]).sum()
        uni = (masks['A'] | masks[t]).sum()
        onlyA = (masks['A'] & ~masks[t]).sum()
        onlyT = (masks[t] & ~masks['A']).sum()
        print(f'  IoU A-{t} {inter / uni:.4f} onlyA={onlyA} only{t}={onlyT}')
        diff = np.zeros(masks['A'].shape + (3,), np.uint8)
        diff[masks['A'] & masks[t]] = (128, 128, 128)
        diff[masks['A'] & ~masks[t]] = (255, 0, 0)
        diff[masks[t] & ~masks['A']] = (0, 255, 0)
        Image.fromarray(diff).save(WORK + f'outline_{v}_A_vs_{t}.png')

# grey-backed composites for viewing
for t in TIERS:
    for v in VIEWS:
        a = Image.open(ROOT + TIERS[t] + v + '.png').convert('RGBA')
        bg = Image.new('RGBA', a.size, (128, 128, 128, 255))
        bg.alpha_composite(a)
        bg.convert('RGB').save(WORK + f'grey_{t}_{v}.png')
