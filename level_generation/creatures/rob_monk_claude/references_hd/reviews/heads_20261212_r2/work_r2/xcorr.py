import numpy as np
from PIL import Image

A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'


def L(p):
    return np.asarray(Image.open(p).convert('L')).astype(float)


a = L(A + '01_front.png')
c = L(C + '01_front.png')


def best(ref, mov, box, rng=14):
    x0, y0, x1, y1 = box
    r = ref[y0:y1, x0:x1]
    r = (r - r.mean()) / (r.std() + 1e-6)
    res = []
    for dy in range(-rng, rng + 1):
        for dx in range(-rng, rng + 1):
            m = mov[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
            m = (m - m.mean()) / (m.std() + 1e-6)
            res.append(((r * m).mean(), dx, dy))
    res.sort(reverse=True)
    return res[0]


for name, box in (('nose', (595, 560, 665, 610)), ('mouth', (595, 625, 665, 660)), ('chin', (570, 660, 690, 735))):
    print(name, 'C relative to A (score, dx, dy):', best(a, c, box))
