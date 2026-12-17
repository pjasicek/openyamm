import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd/'
OUT = ROOT + 'reviews/work_r1/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_claude/references_hd/'


def core_box(path, thr=128):
    a = np.array(Image.open(path).convert('RGBA'))[..., 3]
    ys, xs = np.where(a > thr)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


for n in ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']:
    print('body', n, core_box(ROOT + n), 'base', core_box(BASE + n))
parts = ['part_shirt/00_three_quarter.png', 'part_shirt/01_front.png', 'part_shirt/02_back.png',
         'part_helmet/00_three_quarter.png', 'part_helmet/01_front.png', 'part_helmet/03_left.png',
         'part_boot/00_three_quarter.png', 'part_boot/01_front.png', 'part_boot/03_left.png',
         'prop_pickaxe/00_three_quarter.png', 'prop_pickaxe/01_face.png', 'prop_pickaxe/02_edge.png']
for p in parts:
    b = core_box(ROOT + p)
    print(p, b, 'size', b[2] - b[0], b[3] - b[1])
    a = np.array(Image.open(ROOT + p).convert('RGBA'))[..., 3]
    weak = (a > 0) & (a <= 128)
    ys, xs = np.where(weak)
    far = ((xs < b[0] - 20) | (xs > b[2] + 20) | (ys < b[1] - 20) | (ys > b[3] + 20)).sum()
    print('   weak px', int(weak.sum()), 'weak px >20 px outside core', int(far))
    im = Image.open(ROOT + p).convert('RGBA')
    pad = 30
    c = im.crop((max(0, b[0] - pad), max(0, b[1] - pad), min(1024, b[2] + pad), min(1536, b[3] + pad)))
    g = Image.new('RGBA', c.size, (255, 0, 255, 255))
    g.alpha_composite(c)
    g.convert('RGB').save(OUT + 'crop_' + p.replace('/', '_'))

# overlay parts on 00 body master at their own canvas positions
body = Image.open(ROOT + '00_three_quarter.png').convert('RGBA')
for p in ['part_shirt/00_three_quarter.png', 'part_helmet/00_three_quarter.png', 'part_boot/00_three_quarter.png']:
    part = Image.open(ROOT + p).convert('RGBA')
    pa = np.array(part)[..., 3] > 128
    ba = np.array(body)[..., 3] > 128
    over = np.zeros((1536, 1024, 3), np.uint8)
    over[ba] = (120, 120, 120)
    over[pa & ~ba] = (255, 0, 0)
    over[pa & ba] = (0, 200, 0)
    Image.fromarray(over).save(OUT + 'overlay00_' + p.split('/')[0] + '.png')

# boot vs 01/03 masks: does the filled region fall under part masks
for v in ['01_front', '02_back', '03_left', '04_right']:
    m = np.array(Image.open(ROOT + 'raw/conform_part_mask_' + v + '.png').convert('L')) > 0
    ys, xs = np.where(m)
    print('mask', v, int(m.sum()))
