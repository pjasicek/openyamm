import numpy as np
from PIL import Image

# Right view (04): base arm runs at about x 1085-1135 over y 380-478. Count base-solid pixels there that the
# tier leaves empty (paint for the arm missing), and print the per-row run of tier solid pixels.
ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m282_claude/references_hd'
bm = np.asarray(Image.open(BASE + '/04_right.png').convert('RGBA'))[..., 3] > 127
for tier, folder in {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}.items():
    m = np.asarray(Image.open(folder + '/04_right.png').convert('RGBA'))[..., 3] > 127
    hole = bm & ~m
    region = hole[380:478, 1060:1160]
    print(tier, 'base-only px in arm box:', int(region.sum()))
    for y in (400, 420, 440, 460, 475):
        row_b = np.nonzero(bm[y, 1000:1300])[0]
        row_t = np.nonzero(m[y, 1000:1300])[0]
        def runs(r):
            if r.size == 0:
                return []
            out, s = [], r[0]
            for a, b in zip(r[:-1], r[1:]):
                if b != a + 1:
                    out.append((1000 + s, 1000 + a))
                    s = b
            out.append((1000 + s, 1000 + r[-1]))
            return out
        print(f'   y={y} base runs {runs(row_b)}  tier runs {runs(row_t)}')
