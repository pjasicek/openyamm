from PIL import Image
import numpy as np
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/'
for f in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(ROOT + f + '.png').convert('RGBA'))[:, :, 3]
    lab, n = ndimage.label(a > 0)
    idx = np.arange(1, n + 1)
    sizes = ndimage.sum(np.ones_like(a), lab, idx)
    maxa = ndimage.maximum(a, lab, idx)
    com = ndimage.center_of_mass(np.ones_like(a), lab, idx)
    order = np.argsort(-sizes)[1:6]
    print(f, 'strays with alpha>=128:', int(((maxa >= 128) & (sizes < sizes.max())).sum()))
    for i in order:
        print('   size', int(sizes[i]), 'max alpha', int(maxa[i]), 'at y,x', tuple(int(v) for v in com[i]))
