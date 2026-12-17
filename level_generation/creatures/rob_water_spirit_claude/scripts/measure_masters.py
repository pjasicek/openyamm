"""Alpha bounding boxes of the water spirit masters (all tiers) and of named crops, to size the fins and fluke against
the figure. Usage: measure_masters.py <references_hd dir>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(sys.argv[1])
for tier in ('', 'tier_b', 'tier_c'):
    for v in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
        a = np.asarray(Image.open(root / tier / f'{v}.png').convert('RGBA'))[..., 3] > 16
        ys, xs = np.nonzero(a)
        cols = a.any(0)
        # column profile of the figure's height (top row per column) to find the head and the fluke
        top = np.where(cols, a.argmax(0), -1)
        bot = np.where(cols, a.shape[0] - 1 - a[::-1].argmax(0), -1)
        print(f'{tier or "a":7s} {v:17s} bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}')
        if v == '03_left':
            # fluke: rightmost 140 px of the figure
            x0 = xs.max() - 140
            sub = a[:, x0:]
            yy, xx = np.nonzero(sub)
            print(f'        fluke region x {x0 + xx.min()}-{x0 + xx.max()} y {yy.min()}-{yy.max()}')
            for x in range(xs.max() - 200, xs.max() + 1, 20):
                print(f'        col {x}: y {top[x]}-{bot[x]}')
