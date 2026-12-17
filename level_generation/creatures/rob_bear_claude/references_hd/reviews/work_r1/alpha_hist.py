import numpy as np
from PIL import Image

root = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd/'
for n in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    al = np.array(Image.open(root + n + '.png').convert('RGBA'))[..., 3]
    nz = al[al > 0]
    print(n, 'max', al.max(), 'pcts of alpha>0: p1 %d p5 %d p50 %d p95 %d' % tuple(np.percentile(nz, [1, 5, 50, 95])))
    for lo, hi in [(1, 9), (10, 63), (64, 191), (192, 249), (250, 255)]:
        print('   %3d-%3d: %.4f' % (lo, hi, ((al >= lo) & (al <= hi)).mean()))
