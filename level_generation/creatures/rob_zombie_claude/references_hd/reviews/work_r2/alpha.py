from pathlib import Path
from PIL import Image
import numpy as np

R = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd')
BASE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_claude/references_hd')
W = R / 'reviews/work_r2'
for name in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    for lab, f in [('new', R / f'{name}.png'), ('base', BASE / f'{name}.png')]:
        a = np.array(Image.open(f).convert('RGBA'))[..., 3].astype(int)
        h = np.histogram(a, bins=[0, 1, 9, 64, 192, 250, 255, 256])[0]
        ys, xs = np.nonzero(a > 16)
        print(name, lab, 'max', a.max(), 'hist[0|1-8|9-63|64-191|192-249|250-254|255]', list(h),
              'bbox>16', xs.min(), ys.min(), xs.max(), ys.max())
    a = np.array(Image.open(R / f'{name}.png').convert('RGBA'))[..., 3]
    # haze map: alpha 1..16 white
    m = ((a > 0) & (a <= 16)).astype(np.uint8) * 255
    Image.fromarray(m).save(W / f'haze_{name}.png')
    # base vs new alpha diff
    b = np.array(Image.open(BASE / f'{name}.png').convert('RGBA'))[..., 3]
    vis = np.zeros(a.shape + (3,), np.uint8)
    vis[(a > 128) & (b > 128)] = (128, 128, 128)
    vis[(a > 128) & (b <= 128)] = (0, 80, 255)
    vis[(a <= 128) & (b > 128)] = (255, 0, 0)
    Image.fromarray(vis).save(W / f'adiff_{name}.png')
    print('   added', ((a > 128) & (b <= 128)).sum(), 'dropped', ((a <= 128) & (b > 128)).sum())
