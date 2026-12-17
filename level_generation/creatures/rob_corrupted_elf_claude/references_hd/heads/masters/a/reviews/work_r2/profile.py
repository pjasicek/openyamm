from pathlib import Path
from PIL import Image
import numpy as np

PROJ = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
MAST = PROJ / 'masters/a/head'
BASE = PROJ / 'masters/a/base'

for v, side in (('04_right', 'max'), ('03_left', 'min')):
    m = np.array(Image.open(MAST / f'{v}.png'))[:, :, 3] > 0
    b = np.array(Image.open(BASE / f'{v}.png'))[:, :, 3] > 0
    print(v)
    for y in range(380, 960, 10):
        mx = np.nonzero(m[y])[0]
        bx = np.nonzero(b[y])[0]
        f = (lambda a: a.max()) if side == 'max' else (lambda a: a.min())
        print(f'  y{y}: master {f(mx) if mx.size else None}  base {f(bx) if bx.size else None}')
# whole-silhouette IoU master vs base
for v in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    m = np.array(Image.open(MAST / f'{v}.png'))[:, :, 3] > 0
    b = np.array(Image.open(BASE / f'{v}.png'))[:, :, 3] > 0
    print(v, 'IoU', round((m & b).sum() / (m | b).sum(), 3), 'master only', int((m & ~b).sum()),
          'base only', int((b & ~m).sum()))
