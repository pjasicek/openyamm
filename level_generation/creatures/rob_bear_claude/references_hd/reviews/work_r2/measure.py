import sys
import numpy as np
from PIL import Image

base = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd/'
out = base + 'reviews/work_r2/'
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

try:
    from scipy import ndimage
except ImportError:
    ndimage = None

for n in names:
    im = Image.open(base + n + '.png')
    print('==', n, im.size, im.mode)
    a = np.array(im.convert('RGBA'))
    al = a[..., 3].astype(int)
    rgb = a[..., :3].astype(int)
    tot = al.size
    print(' alpha0 %.3f  alpha255 %.3f  partial %.3f' % ((al == 0).sum() / tot, (al == 255).sum() / tot,
                                                         ((al > 0) & (al < 255)).sum() / tot))
    print(' rgb nonzero under alpha0:', int(((al == 0) & (rgb.sum(-1) > 0)).sum()))
    mask = al > 128
    ys, xs = np.nonzero(mask)
    print(' bbox(a>128) x %d-%d y %d-%d  w %d h %d' % (xs.min(), xs.max(), ys.min(), ys.max(),
                                                      xs.max() - xs.min(), ys.max() - ys.min()))
    lo = (al > 0) & (al <= 128)
    print(' faint px (0<a<=128):', int(lo.sum()))
    if ndimage is not None:
        lab, k = ndimage.label(al > 0)
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, k + 1))
        big = int(np.argmax(sizes)) + 1
        stray = (lab > 0) & (lab != big)
        print(' components', k, 'largest', int(sizes.max()), 'stray px', int(stray.sum()),
              'stray max alpha', int(al[stray].max()) if stray.any() else 0)
        lab2, k2 = ndimage.label(mask)
        s2 = ndimage.sum(np.ones_like(al), lab2, range(1, k2 + 1))
        print(' solid components', k2, sorted([int(s) for s in s2])[-4:])
    # paw bands: for the bottom 120 rows list runs of opaque columns per 10-row band
    ymax = ys.max()
    for y0 in range(ymax - 110, ymax + 1, 20):
        band = mask[y0:y0 + 20].any(axis=0)
        runs = []
        x = 0
        while x < band.size:
            if band[x]:
                s = x
                while x < band.size and band[x]:
                    x += 1
                if x - s > 8:
                    runs.append((s, x - 1))
            x += 1
        print('  rows %d-%d runs %s' % (y0, y0 + 19, runs))
    # lowest opaque row per run of columns (paw floor contact)
    # visual alpha map
    vis = np.zeros((al.shape[0], al.shape[1], 3), np.uint8)
    vis[..., 0] = np.where((al > 0) & (al < 255), 255, 0)
    vis[..., 1] = np.where(al == 255, 160, 0)
    vis[..., 2] = np.where((al == 0) & (rgb.sum(-1) > 0), 255, 0)
    Image.fromarray(vis).save(out + n + '_alpha.png')
    # composite on white and on mid grey
    for bg, tag in ((255, 'white'), (128, 'grey')):
        f = al[..., None] / 255.0
        c = (rgb * f + bg * (1 - f)).astype(np.uint8)
        Image.fromarray(c).save(out + n + '_' + tag + '.png')
