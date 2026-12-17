"""Reviewer 2: eye/flame zoom and colour stats per view; hair top zoom for the crest."""
from pathlib import Path

import numpy as np
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
OUT = HEAD / 'reviews' / 'work_r2'


def comp(v):
    im = Image.open(HEAD / f'{v}.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


crops = {
    'eyes_01_front': ('01_front', (420, 500, 610, 700), 4),
    'eyes_00_tq': ('00_three_quarter', (620, 510, 780, 700), 4),
    'eyes_04_right': ('04_right', (620, 540, 740, 700), 4),
    'hair_01_front': ('01_front', (340, 370, 700, 560), 2),
    'hair_00_tq': ('00_three_quarter', (360, 370, 740, 620), 2),
    'hair_04_right': ('04_right', (280, 370, 720, 720), 2),
    'chin_01_front': ('01_front', (420, 700, 620, 790), 4),
}
for name, (v, box, s) in crops.items():
    c = comp(v).crop(box)
    c.resize((c.width * s, c.height * s), Image.NEAREST).save(OUT / f'{name}.png')

# Eye core colour: pixels with luminance in the top band inside the eye boxes
for v, boxes in (('01_front', ((440, 640, 500, 690), (530, 640, 590, 690))),
                 ('00_three_quarter', ((650, 645, 700, 685), (725, 645, 765, 685))),
                 ('04_right', ((660, 640, 710, 680),))):
    m = np.asarray(Image.open(HEAD / f'{v}.png').convert('RGB')).astype(np.int32)
    for box in boxes:
        x0, y0, x1, y1 = box
        sub = m[y0:y1, x0:x1].reshape(-1, 3)
        r, g, b = sub[:, 0], sub[:, 1], sub[:, 2]
        glow = (r > 200) & (g > 90)
        core = glow & (g > 170)
        print(v, box, 'glow px', int(glow.sum()), 'mean', sub[glow].mean(0).round(0).tolist() if glow.any() else '-',
              '| core(G>170) px', int(core.sum()), 'mean', sub[core].mean(0).round(0).tolist() if core.any() else '-',
              '| near-white (all>200)', int(((r > 200) & (g > 200) & (b > 200)).sum()))
