from PIL import Image
import numpy as np
from scipy import ndimage

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/reviews/work_r3/'
H = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/'

for f in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(H + f + '.png').convert('RGBA'))
    al = a[..., 3]
    for thr in (1, 8, 64):
        lab, n = ndimage.label(al >= thr)
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
        big = sizes.max() if n else 0
        small = [(int(s)) for s in sizes if s < big]
        print(f, 'thr', thr, 'components', n, 'main', int(big), 'others', len(small), 'px in others', sum(small),
              'largest other', max(small) if small else 0)
    # faint alpha pixels away from body (alpha 1..63)
    faint = (al > 0) & (al < 64)
    print('  faint px total', int(faint.sum()))
    # mask visualization: alpha>0 as white on black
    vis = np.zeros(al.shape + (3,), np.uint8)
    vis[al > 0] = (255, 255, 255)
    vis[(al > 0) & (al < 64)] = (255, 0, 0)
    Image.fromarray(vis).save(W + f + '_alpha.png')
