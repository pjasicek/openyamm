import sys
from pathlib import Path

import numpy as np
from PIL import Image

HD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd')
OUT = HD / 'reviews' / 'work_r3'
NAMES = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def stats(path):
    im = Image.open(path)
    print(path.name, im.size, im.mode)
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    print('  alpha 0: %.3f  255: %.3f  partial: %.4f' % ((al == 0).mean(), (al == 255).mean(),
                                                         ((al > 0) & (al < 255)).mean()))
    ys, xs = np.nonzero(al > 16)
    print('  bbox a>16: x %d..%d  y %d..%d  margins L%d R%d T%d B%d' % (
        xs.min(), xs.max(), ys.min(), ys.max(), xs.min(), al.shape[1] - 1 - xs.max(), ys.min(),
        al.shape[0] - 1 - ys.max()))
    # semi-transparent speckle: count pixels with low alpha far from the opaque body
    low = (al > 0) & (al < 128)
    print('  low alpha (1..127) px: %d' % low.sum())
    # rgb under alpha 0
    z = al == 0
    if z.any():
        print('  RGB under alpha0 max: %s' % a[z][:, :3].max(axis=0))
    # edges of canvas
    print('  border alpha max: top %d bottom %d left %d right %d' % (al[0].max(), al[-1].max(), al[:, 0].max(),
                                                                     al[:, -1].max()))
    return a


def on_bg(a, colour):
    rgb = a[..., :3].astype(float)
    al = a[..., 3:4].astype(float) / 255.0
    bg = np.array(colour, float).reshape(1, 1, 3)
    return Image.fromarray((rgb * al + bg * (1 - al)).astype(np.uint8))


def main():
    for n in NAMES:
        a = stats(HD / (n + '.png'))
        on_bg(a, (255, 0, 255)).save(OUT / (n + '_magenta.png'))
        Image.fromarray(a[..., 3]).save(OUT / (n + '_alpha.png'))
    a = stats(HD / 'tier_c' / '00_three_quarter.png')
    on_bg(a, (255, 0, 255)).save(OUT / 'tierc00_magenta.png')


main()
