import numpy as np
from PIL import Image, ImageDraw

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r1/'
views = ['01_front', '02_back', '03_left', '04_right']

for v in views:
    b = np.array(Image.open(BASE + v + '.png').convert('RGBA'))
    bm = b[:, :, 3] > 127
    for name, d in (('A', A), ('C', C)):
        im = Image.open(d + v + '.png')
        arr = np.array(im.convert('RGBA'))
        a = arr[:, :, 3]
        m = a > 127
        outside = (m & ~bm).sum()
        hole = (bm & ~m).sum()
        partial = ((a > 0) & (a < 255)).sum()
        adiff = (np.abs(a.astype(int) - b[:, :, 3].astype(int)) > 8).sum()
        inside = arr[bm & m][:, :3].astype(int)
        nearblack = (inside.max(axis=1) < 15).mean() * 100
        print(v, name, im.mode, im.size, 'outside', outside, 'hole', hole, 'alpha>8 off', adiff,
              'partial', partial, 'iou %.5f' % ((m & bm).sum() / (m | bm).sum()), 'nearblack %.2f%%' % nearblack)

# edge overlay of base onto paint, front, full and face crop
for name, d in (('A', A), ('C', C)):
    for v in views:
        bl = np.array(Image.open(BASE + v + '.png').convert('L')).astype(float)
        gy, gx = np.gradient(bl)
        e = np.hypot(gx, gy) > 20
        p = np.array(Image.open(d + v + '.png').convert('RGB')).copy()
        p[e] = (0, 255, 0)
        Image.fromarray(p).save(OUT + f'edges_{name}_{v}.png')
        if v == '01_front':
            Image.fromarray(p).crop((420, 400, 820, 800)).resize((800, 800), Image.NEAREST).save(
                OUT + f'edges_face_{name}.png')
