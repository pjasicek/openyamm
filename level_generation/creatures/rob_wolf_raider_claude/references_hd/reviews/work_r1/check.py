import os
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude/references_hd'
WORK = os.path.join(ROOT, 'reviews', 'work_r1')
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for n in names:
    im = Image.open(os.path.join(ROOT, n + '.png'))
    print(n, im.size, im.mode)
    a = np.array(im.convert('RGBA'))[:, :, 3].astype(int)
    h, w = a.shape
    corners = [a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]]
    solid = a > 128
    ys, xs = np.nonzero(solid)
    print('  corners', corners, 'bbox(a>128) x', xs.min(), xs.max(), 'y', ys.min(), ys.max(),
          'margins L', xs.min(), 'R', w - 1 - xs.max(), 'T', ys.min(), 'B', h - 1 - ys.max())
    semi = (a > 0) & (a < 255)
    print('  nonzero px', int((a > 0).sum()), 'semi px', int(semi.sum()), 'solid', int(solid.sum()))
    lab, nl = ndimage.label(a > 0)
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, nl + 1))
    order = np.argsort(sizes)[::-1]
    big = sizes[order[0]] if nl else 0
    stray = sizes[order[1:]] if nl > 1 else np.array([])
    print('  components', nl, 'largest', int(big), 'stray total', int(stray.sum()), 'stray >=50', int((stray >= 50).sum()))
    # stray alpha max outside largest component
    mask_big = lab == (order[0] + 1)
    outside = a * (~mask_big)
    print('  max alpha outside main body', int(outside.max()), 'px outside with a>32', int((outside > 32).sum()))
    # visualize alpha boosted
    vis = np.clip(a * 8, 0, 255).astype(np.uint8)
    Image.fromarray(vis).save(os.path.join(WORK, n + '_alpha_x8.png'))
    # composite on white and magenta
    rgba = np.array(im.convert('RGBA')).astype(float)
    for nm, bg in (('white', (255, 255, 255)), ('magenta', (255, 0, 255))):
        al = rgba[:, :, 3:4] / 255.0
        comp = rgba[:, :, :3] * al + np.array(bg) * (1 - al)
        Image.fromarray(comp.astype(np.uint8)).save(os.path.join(WORK, n + '_on_' + nm + '.png'))
