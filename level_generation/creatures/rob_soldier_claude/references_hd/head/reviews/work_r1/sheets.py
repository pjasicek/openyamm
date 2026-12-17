"""Reviewer 1: diff grid, stray-alpha report and side-by-side base/tier crops."""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
BASE = ROOT / 'mm6_gua_rebuild_claude/references_head'
HEAD = ROOT / 'rob_soldier_claude/references_hd/head'
WORK = HEAD / 'reviews/work_r1'
NAMES = ['01_front.png', '02_back.png', '03_left.png', '04_right.png']
BASES = ['00_front.png', '03_back.png', '02_left.png', '04_right.png']
TIERS = [('A', HEAD / 'clean'), ('B', HEAD / 'tier_b/clean'), ('C', HEAD / 'tier_c/clean')]

grid = Image.new('RGB', (4 * 400, 3 * 400), (0, 0, 0))
for r, (tier, _) in enumerate(TIERS):
    for c, n in enumerate(NAMES):
        im = Image.open(WORK / f'diff_{tier}_{n}').crop((130, 60, 510, 570)).resize((400, 400))
        grid.paste(im, (c * 400, r * 400))
grid.save(WORK / 'diff_grid.png')

# stray alpha islands: visible pixels far from the main body
for tier, folder in TIERS:
    for n in NAMES:
        a = np.asarray(Image.open(folder / n).convert('RGBA'))[..., 3]
        vis = a > 8
        ys, xs = np.nonzero(vis)
        far = vis.copy()
        far[150:1110, 250:1020] = False
        print(tier, n, 'visible outside box:', int(far.sum()), 'max alpha there:', int(a[far].max()) if far.any() else 0)

# overlay on grey: base | A | B | C for each view, full res columns at half scale
for n, b in zip(NAMES, BASES):
    ims = [Image.open(BASE / b).convert('RGBA')] + [Image.open(f / n).convert('RGBA') for _, f in TIERS]
    row = Image.new('RGB', (4 * 760, 980), (128, 128, 128))
    for i, im in enumerate(ims):
        bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        row.paste(bg.convert('RGB').crop((250, 140, 1010, 1120)), (i * 760, 0))
    row.save(WORK / f'row_{n}')
