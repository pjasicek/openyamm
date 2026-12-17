import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd')
OUT = ROOT / 'reviews' / 'work_r1'
NAMES = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def composite(img, bg):
    a = img[..., 3:4].astype(np.float32) / 255.0
    rgb = img[..., :3].astype(np.float32)
    return (rgb * a + np.array(bg, np.float32) * (1 - a)).astype(np.uint8)


for name in NAMES:
    im = Image.open(ROOT / f'{name}.png')
    print('==', name, im.size, im.mode)
    arr = np.array(im.convert('RGBA'))
    a = arr[..., 3]
    h, w = a.shape
    print(' alpha 0: %.3f  255: %.3f  partial: %.3f' % ((a == 0).mean(), (a == 255).mean(),
                                                         ((a > 0) & (a < 255)).mean()))
    solid = a >= 128
    ys, xs = np.nonzero(solid)
    print(' bbox a>=128: x %d-%d y %d-%d  margins L%d R%d T%d B%d' % (
        xs.min(), xs.max(), ys.min(), ys.max(), xs.min(), w - 1 - xs.max(), ys.min(), h - 1 - ys.max()))
    anyp = a > 0
    ys2, xs2 = np.nonzero(anyp)
    print(' bbox a>0: x %d-%d y %d-%d' % (xs2.min(), xs2.max(), ys2.min(), ys2.max()))
    lab, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    print(' solid components:', n, 'largest sizes', [int(sizes[i]) for i in order[:6]])
    # faint haze: low alpha pixels not adjacent to solid body
    dil = ndimage.binary_dilation(solid, iterations=6)
    haze = (a > 0) & (a < 128) & ~dil
    print(' detached low-alpha px (a 1-127, >6px from body): %d, max a there %d' % (
        haze.sum(), a[haze].max() if haze.any() else 0))
    haze2 = (a >= 16) & (a < 128) & ~dil
    print(' detached a>=16: %d' % haze2.sum())
    # rgb under alpha 0
    z = a == 0
    print(' rgb max under alpha0:', arr[..., :3][z].max() if z.any() else None)
    Image.fromarray(composite(arr, (255, 255, 255))).save(OUT / f'{name}_white.png')
    Image.fromarray(composite(arr, (255, 0, 255))).save(OUT / f'{name}_magenta.png')
    vis = np.zeros((h, w, 3), np.uint8)
    vis[..., 0] = a
    vis[..., 1] = np.where(haze2, 255, 0)
    Image.fromarray(vis).save(OUT / f'{name}_alpha.png')
