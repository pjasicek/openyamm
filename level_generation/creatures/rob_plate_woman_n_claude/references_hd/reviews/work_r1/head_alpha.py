import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd'
for t in ('head', 'tier_b/head', 'tier_c/head'):
    for v in ('01_front', '02_back', '03_left', '04_right'):
        im = Image.open(f'{ROOT}/{t}/{v}.png')
        a = np.array(im.convert('RGBA'))
        al = a[..., 3]
        bg = al == 0
        corner = a[5, 5]
        bright_bg = int(((al == 0) & (a[..., :3].min(axis=2) > 200)).sum())
        opaque_white = int(((al > 200) & (a[..., :3].min(axis=2) > 235)).sum())
        ys, xs = np.nonzero(al > 128)
        print(f'{t}/{v}: {im.size} {im.mode} corner={corner.tolist()} transparent={bg.mean():.3f} '
              f'bgBrightRGB={bright_bg} opaqueNearWhite={opaque_white} bbox x[{xs.min()},{xs.max()}] y[{ys.min()},{ys.max()}]')
