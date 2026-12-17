from pathlib import Path
import numpy as np
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/head')
for n in ['01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(HEAD / f'{n}.png'))[..., 3]
    h = np.bincount(a.ravel(), minlength=256)
    top = np.argsort(h)[::-1][:6]
    print(n, 'top alpha values:', [(int(v), int(h[v])) for v in top])
    print('   counts 1-127:', int(h[1:128].sum()), ' 128-239:', int(h[128:240].sum()), ' 240-254:', int(h[240:255].sum()))
    # centre of face alpha
    print('   centre px alpha', a[600, 627], a[400, 627], a[900, 627])
