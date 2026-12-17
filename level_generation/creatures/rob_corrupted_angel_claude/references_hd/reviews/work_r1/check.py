import sys
import numpy as np
from PIL import Image
from scipy import ndimage

P = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/'
B = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/v2/'
HB = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m150_v2/'
W = P + 'reviews/work_r1/'


def stats(path, basepath, tag):
    im = Image.open(path)
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    print(tag, im.size, im.mode)
    print('  alpha0 %.3f alpha255 %.3f semi %.4f' % ((al == 0).mean(), (al == 255).mean(),
                                                    ((al > 0) & (al < 255)).mean()))
    m = al > 127
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    print('  components', n, 'largest', [int(sizes[i]) for i in order[:5]])
    weak = (al > 0) & (al <= 127)
    print('  weak alpha px', int(weak.sum()))
    rgb0 = a[..., :3][al == 0]
    print('  rgb under alpha0 max', rgb0.max() if rgb0.size else None)
    # edge pixels: border ring luminance
    er = m & ~ndimage.binary_erosion(m, iterations=2)
    lum = a[..., :3][er].mean(axis=1)
    print('  edge ring mean lum %.1f, frac>220 %.3f' % (lum.mean(), (lum > 220).mean()))
    # cropping: touching canvas border
    print('  touches border', bool(m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()))
    if basepath:
        b = np.array(Image.open(basepath).convert('RGBA'))
        bm = b[..., 3] > 127
        if bm.shape == m.shape:
            iou = (m & bm).sum() / (m | bm).sum()
            print('  IoU vs base %.4f  out %d in %d' % (iou, (m & ~bm).sum(), (bm & ~m).sum()))
    # composite on grey
    g = np.full(a.shape[:2] + (3,), 128, np.float32)
    f = al[..., None] / 255.0
    c = a[..., :3] * f + g * (1 - f)
    Image.fromarray(c.astype(np.uint8)).save(W + tag + '_grey.png')
    # alpha view
    Image.fromarray(al).save(W + tag + '_alpha.png')


for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    stats(P + v + '.png', B + v + '.png', 'body_' + v)
for v in ['01_front', '02_back', '03_left', '04_right']:
    stats(P + 'head/' + v + '.png', HB + v + '.png', 'head_' + v)
