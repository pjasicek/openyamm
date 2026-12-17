import numpy as np
from PIL import Image

base = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd/'
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right', 'tier_c/00_three_quarter']
for n in names:
    a = np.array(Image.open(base + n + '.png').convert('RGBA'))
    al = a[:, :, 3]
    nz = al[al > 0]
    print(n, 'max', al.max(), 'hist of nonzero (bins 0-255 step 32):',
          np.histogram(nz, bins=[1, 32, 64, 96, 128, 160, 192, 224, 250, 255, 256])[0].tolist())
    print('  most common nonzero values', np.bincount(nz).argsort()[-5:][::-1].tolist())
