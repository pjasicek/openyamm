import sys
import numpy as np
from PIL import Image
from scipy import ndimage

NEW = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hound_claude/references_hd/'
OUT = NEW + 'reviews/work_r1/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def load(p):
    im = Image.open(p)
    print(p.split('/')[-1], im.mode, im.size)
    return np.asarray(im.convert('RGBA')).astype(np.float32)


for v in VIEWS:
    n = load(NEW + v + '.png')
    b = load(BASE + v + '.png')
    a = n[..., 3]
    ab = b[..., 3]
    print(v, 'alpha hist: 0=%.3f partial=%.3f 255=%.3f' % (
        (a == 0).mean(), ((a > 0) & (a < 255)).mean(), (a == 255).mean()))
    m = a > 127
    mb = ab > 127
    iou = (m & mb).sum() / (m | mb).sum()
    print('  raw IoU (no fit) %.4f  new area %d base area %d' % (iou, m.sum(), mb.sum()))
    ys, xs = np.nonzero(m)
    print('  new bbox x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
    ys, xs = np.nonzero(mb)
    print('  base bbox x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
    # edge touch
    lowa = a > 10
    print('  edge alpha>10: top %d bottom %d left %d right %d' % (
        lowa[0].sum(), lowa[-1].sum(), lowa[:, 0].sum(), lowa[:, -1].sum()))
    # components
    lab, cnt = ndimage.label(a > 20)
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, cnt + 1))
    big = sizes.max() if cnt else 0
    stray = [(i + 1, int(s)) for i, s in enumerate(sizes) if s < big]
    print('  components %d, main %d, stray total px %d, stray>50px: %d' % (
        cnt, big, sum(s for _, s in stray), sum(1 for _, s in stray if s > 50)))
    # halo: mean luminance of partial alpha pixels' rgb
    part = (a > 0) & (a < 200)
    rgb = n[..., :3]
    lum = rgb.mean(axis=2)
    print('  partial-alpha mean rgb lum %.1f; opaque mean lum %.1f' % (lum[part].mean() if part.any() else -1,
                                                                     lum[a > 250].mean()))
    # composite on grey and on white
    for name, bg in (('grey', 128), ('white', 255)):
        al = a[..., None] / 255.0
        comp = rgb * al + bg * (1 - al)
        Image.fromarray(comp.clip(0, 255).astype(np.uint8)).save(OUT + v + '_' + name + '.png')
    # overlay: base only red, new only green, both grey
    ov = np.zeros(m.shape + (3,), np.uint8)
    ov[m & mb] = (110, 110, 110)
    ov[m & ~mb] = (0, 255, 0)
    ov[~m & mb] = (255, 0, 0)
    Image.fromarray(ov).save(OUT + v + '_overlay.png')
    # base composite on grey for comparison
    al = ab[..., None] / 255.0
    comp = b[..., :3] * al + 128 * (1 - al)
    Image.fromarray(comp.clip(0, 255).astype(np.uint8)).save(OUT + v + '_base_grey.png')
