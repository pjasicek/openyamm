from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
OUT = ROOT / 'reviews' / 'work_r2'
files = [ROOT / '01_front.png', ROOT / 'tier_b' / '01_front.png', ROOT / 'tier_c' / '01_front.png',
         ROOT / 'head' / '01_front.png', ROOT / 'raw' / 'pre_haze' / '01_front.png']
for f in files:
    a = np.array(Image.open(f).convert('RGBA'))[:, :, 3]
    h, _ = np.histogram(a, bins=[0, 1, 64, 128, 192, 250, 255, 256])
    print(f.relative_to(ROOT), h.tolist())
    # count interior pixels (fully surrounded) that are semi-transparent
    inner = a[1:-1, 1:-1]
    nb = np.minimum.reduce([a[:-2, 1:-1], a[2:, 1:-1], a[1:-1, :-2], a[1:-1, 2:]])
    print('  interior semi (all 4 nbrs >0, self<250):', np.count_nonzero((nb > 0) & (inner < 250) & (inner > 0)))
    Image.fromarray(a).resize((512, 768)).save(OUT / ('alpha_' + str(f.relative_to(ROOT)).replace('/', '_')))
