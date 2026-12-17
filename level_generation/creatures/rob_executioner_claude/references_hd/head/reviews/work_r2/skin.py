"""Reviewer 2: skin red of the head masters vs the accepted body master (median of skin-classified px)."""
from pathlib import Path

import numpy as np
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')


def skin_stats(p, box=None):
    im = np.asarray(Image.open(p).convert('RGBA')).astype(np.int32)
    if box:
        x0, y0, x1, y1 = box
        im = im[y0:y1, x0:x1]
    r, g, b, a = im[..., 0], im[..., 1], im[..., 2], im[..., 3]
    sk = (a > 200) & (r > 60) & (g < 0.5 * r) & (b < 0.6 * r) & (r < 235)
    px = im[..., :3][sk]
    return int(sk.sum()), np.median(px, 0).round(0).tolist()


print('body front, chest/arms', skin_stats(HEAD.parent / '01_front.png', (150, 380, 880, 900)))
print('body front, face', skin_stats(HEAD.parent / '01_front.png', (440, 140, 590, 290)))
for v in ('01_front', '00_three_quarter', '03_left', '04_right'):
    print(v, skin_stats(HEAD / f'{v}.png'))
