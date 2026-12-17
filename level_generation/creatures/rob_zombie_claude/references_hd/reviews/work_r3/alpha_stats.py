import sys
import numpy as np
from PIL import Image

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd/'
W = R + 'reviews/work_r3/'
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right',
         'part_shirt/00_three_quarter', 'part_shirt/01_front', 'part_shirt/02_back',
         'part_helmet/00_three_quarter', 'part_helmet/01_front', 'part_helmet/03_left',
         'part_boot/00_three_quarter', 'part_boot/01_front', 'part_boot/03_left',
         'prop_pickaxe/00_three_quarter', 'prop_pickaxe/01_face', 'prop_pickaxe/02_edge']
for n in names:
    im = np.array(Image.open(R + n + '.png').convert('RGBA')).astype(int)
    a = im[..., 3]
    opaque = a > 250
    partial = (a > 5) & (a <= 250)
    ys, xs = np.nonzero(a > 5)
    # count isolated specks: pixels with alpha>5 outside main component approx via labeling
    from scipy import ndimage
    lab, nl = ndimage.label(a > 5)
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, nl + 1)) if nl else []
    big = max(sizes) if nl else 0
    small = sum(1 for s in sizes if s < big * 0.01)
    bright_partial = partial & (im[..., :3].mean(axis=2) > 200)
    print(f'{n:32s} bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} opaque {opaque.sum()} partial {partial.sum()} '
          f'brightpartial {bright_partial.sum()} comps {nl} smallcomps {small} '
          f'edge_touch L{(a[:, :2] > 5).sum()} R{(a[:, -2:] > 5).sum()} T{(a[:2] > 5).sum()} B{(a[-2:] > 5).sum()}')
    bg = Image.new('RGBA', (im.shape[1], im.shape[0]), (128, 128, 128, 255))
    bg.alpha_composite(Image.open(R + n + '.png').convert('RGBA'))
    bg.convert('RGB').save(W + 'grey_' + n.replace('/', '_') + '.png')
    # alpha view
    Image.fromarray((a > 5).astype(np.uint8) * 255).save(W + 'alpha_' + n.replace('/', '_') + '.png')
