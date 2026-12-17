import numpy as np
from PIL import Image
from scipy import ndimage

base = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd/'
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right', 'tier_c/00_three_quarter']
# count leg cross-sections on horizontal scan lines
for n in names:
    a = np.array(Image.open(base + n + '.png').convert('RGBA'))
    al = a[:, :, 3] > 128
    print(n)
    for y in range(500, 1000, 40):
        lab, num = ndimage.label(al[y])
        if num == 0:
            continue
        cents = ndimage.center_of_mass(al[y], lab, range(1, num + 1))
        widths = ndimage.sum(al[y], lab, range(1, num + 1))
        print('  y=%d n=%d' % (y, num), ' '.join('%d(%d)' % (c[0], w) for c, w in zip(cents, widths)))
