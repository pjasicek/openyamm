"""Reviewer 3: halo check on the semi-transparent outline pixels."""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
for t in ['nocloak_a', 'nocloak_b']:
    for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
        a = np.asarray(Image.open(ROOT / t / f'{v}.png').convert('RGBA')).astype(int)
        al = a[..., 3]
        edge = (al > 16) & (al < 240)
        rgb = a[..., :3][edge]
        lum = rgb.mean(axis=1)
        print(t, v, 'edge px', edge.sum(), 'white(>220)', int((lum > 220).sum()), 'mean lum', round(lum.mean(), 1),
              'interior mean lum', round(a[..., :3][al == 255].mean(), 1))
