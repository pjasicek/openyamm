import os
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
# (dir, hue range in degrees of the base's old colour that must be gone, label)
CHECKS = [
    ('mm7_m258_claude/references_hd', 160, 200, 'teal (base ref)'),
    ('rob_griffin_claude/references_hd', 160, 200, 'teal'),
    ('rob_griffin_claude/references_hd/tier_c', 160, 200, 'teal'),
    ('mm7_m266_claude/references_hd', 215, 265, 'blue-violet (base ref)'),
    ('rob_hydra_claude/references_hd', 215, 265, 'blue-violet'),
]
for d, h0, h1, label in CHECKS:
    row = []
    for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
        im = Image.open(os.path.join(ROOT, d, v + '.png')).convert('RGBA')
        a = np.array(im)[:, :, 3] > 200
        hsv = np.array(im.convert('RGB').convert('HSV')).astype(float)
        hue = hsv[:, :, 0] * 360 / 255
        sel = a & (hue >= h0) & (hue <= h1) & (hsv[:, :, 1] > 70) & (hsv[:, :, 2] > 50)
        ys, xs = np.nonzero(sel)
        box = f'[{xs.min()},{ys.min()},{xs.max()},{ys.max()}]' if len(xs) else '-'
        row.append(f'{v[:2]} {sel.sum()} ({100 * sel.sum() / a.sum():.2f}%) {box}')
    print(label, d.split('/')[0], ' | '.join(row))
