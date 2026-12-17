import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212/work_r1/'
for name, d in (('A', A), ('C', A + 'tier_c/')):
    for v in ('01_front', '04_right'):
        arr = np.array(Image.open(d + v + '.png').convert('RGBA')).astype(int)
        m = arr[:, :, 3] > 127
        nb = m & (arr[:, :, :3].max(axis=2) < 12)
        ys, xs = np.nonzero(nb)
        if len(ys):
            print(name, v, 'nearblack bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max(), 'n', len(ys))
            hist = np.bincount(ys // 50)
            print('   rows/50:', {i * 50: int(c) for i, c in enumerate(hist) if c})
        # dark (<30) inside
        dk = m & (arr[:, :, :3].max(axis=2) < 30)
        ys, xs = np.nonzero(dk)
        print('   dark<30 n', len(ys), 'rows/50', {i * 50: int(c) for i, c in enumerate(np.bincount(ys // 50)) if c})
    # composite on magenta to see alpha
    im = Image.open(d + '01_front.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 0, 255, 255))
    bg.alpha_composite(im)
    bg.convert('RGB').crop((330, 700, 930, 1140)).save(OUT + f'magenta_lower_{name}.png')
