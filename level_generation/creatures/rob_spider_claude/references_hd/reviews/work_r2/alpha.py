import sys
import numpy as np
from PIL import Image

base = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd/'
work = base + 'reviews/work_r2/'
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for n in names:
    im = Image.open(base + n + '.png')
    print(n, im.size, im.mode)
    a = np.array(im.convert('RGBA'))
    al = a[:, :, 3]
    tot = al.size
    print('  alpha0 %.1f%%  alpha255 %.1f%%  partial %.2f%%' % (
        100 * (al == 0).mean(), 100 * (al == 255).mean(), 100 * ((al > 0) & (al < 255)).mean()))
    ys, xs = np.nonzero(al > 16)
    print('  bbox x %d-%d y %d-%d (margins L%d R%d T%d B%d)' % (
        xs.min(), xs.max(), ys.min(), ys.max(), xs.min(), im.size[0] - 1 - xs.max(), ys.min(),
        im.size[1] - 1 - ys.max()))
    # low alpha specks: alpha between 1 and 128
    low = (al > 0) & (al < 128)
    print('  low-alpha px %d' % low.sum())
    # rgb under alpha 0
    z = al == 0
    print('  max rgb under alpha0', a[z][:, :3].max() if z.any() else None)
    # composite on white and on magenta to view fringes
    rgb = a[:, :, :3].astype(float)
    af = al[:, :, None].astype(float) / 255
    for bgname, bg in (('white', (255, 255, 255)), ('magenta', (255, 0, 255))):
        out = rgb * af + np.array(bg) * (1 - af)
        Image.fromarray(out.astype(np.uint8)).save(work + n + '_on_' + bgname + '.png')
    # alpha map
    Image.fromarray(al).save(work + n + '_alpha.png')
    # stray components: count connected components of alpha>16
    try:
        from scipy import ndimage
        lab, num = ndimage.label(al > 16)
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, num + 1))
        sizes = sorted(sizes, reverse=True)
        print('  components', num, 'largest', [int(s) for s in sizes[:6]])
    except ImportError:
        pass
