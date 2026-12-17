import numpy as np
from PIL import Image

A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'


def lum(p):
    return np.array(Image.open(p).convert('L')).astype(float)


a = lum(A + '01_front.png')
c = lum(C + '01_front.png')
for (y0, y1, label) in ((570, 615, 'nose'), (625, 670, 'mouth'), (560, 680, 'nose+mouth')):
    ref = a[y0:y1, 595:665]
    ref = (ref - ref.mean()) / ref.std()
    best = None
    for dy in range(-25, 26):
        for dx in range(-8, 9):
            t = c[y0 + dy:y1 + dy, 595 + dx:665 + dx]
            t = (t - t.mean()) / t.std()
            s = (ref * t).mean()
            if best is None or s > best[0]:
                best = (s, dy, dx)
    print(label, 'C relative to A: dy', best[1], 'dx', best[2], 'corr %.3f' % best[0])
