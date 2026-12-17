import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd/'
WORK = ROOT + 'reviews/work_r3/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': '', 'B': 'tier_b/', 'C': 'tier_c/'}

for t, sub in TIERS.items():
    for v in VIEWS:
        a = np.array(Image.open(ROOT + sub + v + '.png').convert('RGBA'))
        al = a[..., 3].astype(int)
        bins = [0, 1, 4, 16, 64, 128, 200, 255, 256]
        h, _ = np.histogram(al, bins=bins)
        solid = al > 127
        ys, xs = np.nonzero(solid)
        print(f'{t} {v}: hist {dict(zip([f"{bins[i]}-{bins[i+1]-1}" for i in range(len(bins)-1)], h.tolist()))} '
              f'solid bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} '
              f'max alpha outside solid bbox+20: {al[:, :max(xs.min()-20,0)].max() if xs.min()>20 else -1}')
        # amplified alpha view
        amp = np.clip(al * 8, 0, 255).astype(np.uint8)
        Image.fromarray(amp).resize((341, 512)).save(WORK + f'alpha_amp_{t}_{v}.png')
