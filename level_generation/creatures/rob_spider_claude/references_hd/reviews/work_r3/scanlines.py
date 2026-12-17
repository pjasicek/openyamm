from pathlib import Path

import numpy as np
from PIL import Image

HD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd')


def runs(row):
    on = row > 128
    out = []
    x = 0
    n = len(on)
    while x < n:
        if on[x]:
            s = x
            while x < n and on[x]:
                x += 1
            out.append((s, x - 1))
        else:
            x += 1
    return out


for n in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(HD / (n + '.png')).convert('RGBA'))
    al = a[..., 3]
    print(n)
    for y in (600, 700, 800, 860, 900):
        r = runs(al[y])
        print('  y%d: %d runs %s' % (y, len(r), [(s + e) // 2 for s, e in r]))
    # cream bands: bright yellowish pixels below y 600
    rgb = a[..., :3].astype(int)
    cream = (al > 128) & (rgb[..., 0] > 170) & (rgb[..., 1] > 150) & (rgb[..., 2] < 200)
    cream[:600] = False
    from scipy import ndimage
    lab, num = ndimage.label(cream)
    cents = ndimage.center_of_mass(cream, lab, range(1, num + 1))
    sizes = ndimage.sum(cream, lab, range(1, num + 1))
    bands = sorted((int(c[1]), int(c[0]), int(s)) for c, s in zip(cents, sizes) if s > 80)
    print('  cream bands below y600 (x, y, px):', len(bands), bands)
