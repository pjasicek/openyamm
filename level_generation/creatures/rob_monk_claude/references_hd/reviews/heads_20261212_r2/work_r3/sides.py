import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
C = ROOT + 'rob_monk_claude/references_hd/head/tier_c/'
BASE = ROOT + 'rise_of_baa/work_l1/head_bases/rob_monk_hood/'
WORK = ROOT + 'rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r3/'

# left view, upper middle, 2x
im = Image.open(C + '03_left.png').convert('RGB')
im.crop((450, 150, 1000, 600)).resize((1100, 900), Image.NEAREST).save(WORK + 'c_left_zoom.png')
# right view lower-left edge and top speckles
im = Image.open(C + '04_right.png').convert('RGB')
im.crop((180, 120, 620, 560)).resize((880, 880), Image.NEAREST).save(WORK + 'c_right_top.png')
im.crop((180, 760, 620, 1120)).resize((880, 720), Image.NEAREST).save(WORK + 'c_right_bottom.png')
# base and C left/right side by side (fold shading)
for v in ('03_left', '04_right'):
    b = Image.open(BASE + v + '.png').convert('RGB')
    c = Image.open(C + v + '.png').convert('RGB')
    s = Image.new('RGB', (1254 * 2, 1254))
    s.paste(b, (0, 0))
    s.paste(c, (1254, 0))
    s.resize((1254, 627)).save(WORK + 'cmp_%s.png' % v)
# speckle count: isolated bright pixels (lum > neighbours mean + 60)
for v in ('01_front', '02_back', '03_left', '04_right'):
    a = np.array(Image.open(C + v + '.png').convert('RGBA')).astype(float)
    l = a[..., :3].mean(axis=2)
    op = a[..., 3] > 250
    k = np.zeros_like(l)
    for dy in (-2, 0, 2):
        for dx in (-2, 0, 2):
            k += np.roll(np.roll(l, dy, 0), dx, 1)
    k /= 9
    sp = op & (np.abs(l - k) > 50)
    # erode-ish: only interior
    print(v, 'speckle px', sp.sum())
