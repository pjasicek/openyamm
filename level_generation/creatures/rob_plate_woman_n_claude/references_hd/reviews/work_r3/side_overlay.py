from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
WORK = ROOT / 'reviews' / 'work_r3'
for tier, d in [('A', ROOT), ('B', ROOT / 'tier_b'), ('C', ROOT / 'tier_c')]:
    left = Image.open(d / '03_left.png').convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT)
    right = Image.open(d / '04_right.png').convert('RGBA')
    bg = Image.new('RGBA', right.size, (255, 255, 255, 255))
    a = Image.alpha_composite(bg, right)
    b = Image.alpha_composite(bg, left)
    blend = Image.blend(a, b, 0.5).convert('RGB')
    blend.save(WORK / f'side_mirror_blend_{tier}.png')
    # side by side A tier front/back/sides small
row = []
for tier, d in [('A', ROOT), ('B', ROOT / 'tier_b'), ('C', ROOT / 'tier_c')]:
    ims = [Image.open(d / f'{v}.png').convert('RGBA') for v in
           ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']]
    sheet = Image.new('RGBA', (1024 * 5, 1536), (128, 128, 128, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, (1024 * i, 0))
    row.append(sheet.resize((1024 * 5 // 3, 1536 // 3)))
out = Image.new('RGBA', (row[0].width, row[0].height * 3))
for i, r in enumerate(row):
    out.paste(r, (0, r.height * i))
out.convert('RGB').save(WORK / 'all_tiers_sheet.png')
