"""Reviewer 3: colour samples (median RGB of small patches) for skin and leggings, masters vs Maestro."""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')


def med(p, box):
    a = np.asarray(Image.open(p).convert('RGBA'))[box[1]:box[3], box[0]:box[2]]
    m = a[..., 3] > 200
    return tuple(int(v) for v in np.median(a[m][:, :3], axis=0)) if m.any() else None


S = {
    'A front L upper arm (img left)': ('nocloak_a/01_front.png', (300, 420, 320, 460)),
    'A front R forearm (img right)': ('nocloak_a/01_front.png', (700, 560, 715, 600)),
    'A front face strip': ('nocloak_a/01_front.png', (480, 180, 500, 190)),
    'A back upper arm': ('nocloak_a/02_back.png', (330, 450, 350, 490)),
    'A left deltoid': ('nocloak_a/03_left.png', (520, 380, 540, 420)),
    'A front hand': ('nocloak_a/01_front.png', (690, 740, 705, 760)),
    'B front face strip': ('nocloak_b/01_front.png', (480, 180, 500, 190)),
    'B front hand': ('nocloak_b/01_front.png', (690, 740, 705, 760)),
    'B legging thigh front': ('nocloak_b/01_front.png', (430, 900, 460, 960)),
    'B legging back calf': ('nocloak_b/02_back.png', (420, 1050, 450, 1100)),
}
for k, (f, box) in S.items():
    print(k, med(ROOT / f, box))

# Maestro samples (sheet coordinates)
M = {
    'Maestro A upper arm view0': ('xm1208', (30, 110, 40, 140)),
    'Maestro A forearm view0': ('xm1208', (18, 190, 26, 230)),
    'Maestro A back arm view4': ('xm1208', (735, 120, 745, 160)),
    'Maestro B legging thigh view0': ('xm1209', (60, 300, 80, 330)),
    'Maestro B legging view4': ('xm1209', (790, 300, 810, 330)),
    'Maestro B mail sleeve view0': ('xm1209', (20, 180, 30, 210)),
    'Maestro B hood view4': ('xm1209', (830, 30, 850, 60)),
}
for k, (s, box) in M.items():
    print(k, med(NATIVE / s / 'standing_views.png', box))
print('B mail sleeve master', med(ROOT / 'nocloak_b/01_front.png', (300, 560, 320, 600)))
print('B hood master', med(ROOT / 'nocloak_b/02_back.png', (500, 120, 540, 180)))
print('A hood master', med(ROOT / 'nocloak_a/02_back.png', (500, 120, 540, 180)))
