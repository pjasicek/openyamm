from pathlib import Path
from PIL import Image
import numpy as np

H = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a')
for name in ('head', 'base'):
    a = np.array(Image.open(H / name / '00_three_quarter.png').convert('RGB')).astype(float)
    lum = a.mean(axis=2)
    for (x0, x1, y0, y1) in ((400, 540, 515, 580), (270, 330, 515, 580)):
        ys, xs = np.nonzero(lum[y0:y1, x0:x1] < 60)
        print(name, 'eye', (x0, x1), (round(xs.mean() + x0), round(ys.mean() + y0)) if xs.size else None, xs.size)
    reg = lum[730:800, 320:420]
    print(name, 'mouth row', int(reg.mean(axis=1).argmin()) + 730)
