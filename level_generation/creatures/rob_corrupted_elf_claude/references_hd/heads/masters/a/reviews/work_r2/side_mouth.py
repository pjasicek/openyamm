from pathlib import Path
from PIL import Image
import numpy as np

H = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a')
windows = {'04_right': (1020, 1075), '03_left': (180, 235)}
for v, (x0, x1) in windows.items():
    for name in ('head', 'base'):
        a = np.array(Image.open(H / name / f'{v}.png').convert('RGBA')).astype(float)
        lum = a[:, :, :3].mean(axis=2)
        alpha = a[:, :, 3]
        reg = np.where(alpha[720:810, x0:x1] > 0, lum[720:810, x0:x1], 255)
        # mouth crease: darkest row
        row = int(reg.min(axis=1).argmin()) + 720
        # eye: darkest blob in rows 500-570 within a face window
        ex0, ex1 = ((980, 1060) if v == '04_right' else (200, 280))
        er = lum[505:570, ex0:ex1]
        ys, xs = np.nonzero(er < 60)
        print(v, name, 'mouth crease row', row, 'eye', (round(xs.mean() + ex0), round(ys.mean() + 505)) if xs.size else None)
