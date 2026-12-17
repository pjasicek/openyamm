"""Run lengths of opaque segments along chosen rows, devil vs executioner, to compare limb thickness."""
import numpy as np
from PIL import Image

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
D = C + 'rob_devil_claude/references_hd/'
E = C + 'rob_executioner_claude/references_hd/'


def runs(row):
    r = np.concatenate([[0], row.astype(int), [0]])
    d = np.diff(r)
    s = np.nonzero(d == 1)[0]
    e = np.nonzero(d == -1)[0]
    return [(int(a), int(b - a)) for a, b in zip(s, e) if b - a > 4]


for v, rows in [('00_three_quarter', [520, 600, 700, 1000, 1200]), ('01_front', [520, 600, 700, 1000, 1200]),
                ('02_back', [520, 600, 700, 1000, 1200])]:
    a = np.array(Image.open(D + v + '.png').convert('RGBA'))[..., 3] > 128
    b = np.array(Image.open(E + v + '.png').convert('RGBA'))[..., 3] > 128
    print(v)
    for y in rows:
        print(f'  y={y} devil {runs(a[y])}')
        print(f'  y={y} exe   {runs(b[y])}')
