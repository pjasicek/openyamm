import numpy as np
from PIL import Image

A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
la = np.array(Image.open(A + '01_front.png').convert('L')).astype(float)
lc = np.array(Image.open(C + '01_front.png').convert('L')).astype(float)
for name, (y0, y1, x0, x1) in (('nose', (565, 610, 595, 665)), ('mouth', (625, 660, 585, 675)),
                               ('chin', (670, 735, 560, 700))):
    a = la[y0:y1, x0:x1]
    aa = (a - a.mean()) / a.std()
    best = None
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            cc = lc[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
            r = (aa * (cc - cc.mean()) / cc.std()).mean()
            if best is None or r > best[0]:
                best = (round(r, 3), dx, dy)
    print(name, 'C = A shifted by (r, dx, dy)', best)
