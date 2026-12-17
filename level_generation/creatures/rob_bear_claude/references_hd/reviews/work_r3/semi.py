from pathlib import Path
import numpy as np
from PIL import Image

root = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd')
for n in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    al = np.array(Image.open(root / f'{n}.png'))[..., 3].astype(int)
    tot = al.size
    bins = [(1, 8), (8, 32), (32, 128), (128, 250), (250, 254)]
    print(n, ' '.join('%d-%d:%.3f' % (a, b, ((al >= a) & (al < b)).sum() / tot) for a, b in bins),
          'opaque255 %.3f' % ((al == 255).sum() / tot))
    # mean RGB of semi edge pixels vs interior, checks for white halo
    rgb = np.array(Image.open(root / f'{n}.png'))[..., :3].astype(int)
    edge = (al > 32) & (al < 200)
    inner = al == 255
    print('   edge mean rgb', rgb[edge].mean(axis=0).round(1), 'inner mean rgb', rgb[inner].mean(axis=0).round(1))
