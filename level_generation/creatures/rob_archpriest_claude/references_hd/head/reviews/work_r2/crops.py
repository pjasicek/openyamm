import sys
from PIL import Image
import numpy as np

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/'
W = R + 'head/reviews/work_r2/'
N = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1003/'


def bbox(a):
    ys, xs = np.nonzero(a > 0)
    return xs.min(), ys.min(), xs.max(), ys.max()


# body master head crops
for name in ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']:
    im = Image.open(R + 'clean/' + name + '.png').convert('RGBA')
    print(name, im.size)
    a = np.array(im)[:, :, 3]
    print(' bbox', bbox(a))

# Maestro standing view 0 head
m = Image.open(N + 'standing_views.png').convert('RGBA')
print('maestro', m.size)
m.crop((130, 60, 210, 140)).resize((480, 480), Image.NEAREST).save(W + 'maestro_front_head.png')
m.crop((560, 60, 640, 140)).resize((480, 480), Image.NEAREST).save(W + 'maestro_34_head.png')
m.crop((840, 60, 920, 140)).resize((480, 480), Image.NEAREST).save(W + 'maestro_side_head.png')
a2 = Image.open(N + 'attack_front.png')
print('attack', a2.size)

# alpha stats on head masters
for name in ['01_front', '02_back', '03_left', '04_right']:
    im = Image.open(R + 'head/' + name + '.png').convert('RGBA')
    a = np.array(im)[:, :, 3]
    x0, y0, x1, y1 = bbox(a)
    partial = int(((a > 0) & (a < 255)).sum())
    # holes: transparent pixels enclosed within the row span of opaque pixels
    holes = 0
    hole_mask = np.zeros_like(a, dtype=bool)
    for y in range(a.shape[0]):
        row = np.nonzero(a[y] > 128)[0]
        if len(row) == 0:
            continue
        seg = a[y, row[0]:row[-1] + 1] < 16
        holes += int(seg.sum())
        hole_mask[y, row[0]:row[-1] + 1] = seg
    print(name, 'bbox', (x0, y0, x1, y1), 'h', (y1 - y0 + 1) / a.shape[0], 'partial', partial, 'row-holes', holes)
    # composite on magenta to see gaps
    bg = Image.new('RGBA', im.size, (255, 0, 255, 255))
    bg.alpha_composite(im)
    bg.convert('RGB').save(W + name + '_on_magenta.png')
    ys, xs = np.nonzero(hole_mask)
    if len(xs):
        print('  hole x range', xs.min(), xs.max(), 'y range', ys.min(), ys.max())
