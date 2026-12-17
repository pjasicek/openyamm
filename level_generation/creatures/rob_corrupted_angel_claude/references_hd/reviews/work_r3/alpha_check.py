import sys
import numpy as np
from PIL import Image
from scipy import ndimage

PROJ = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/v2'
HEAD = PROJ + '/head'
HEADBASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m150_v2'
OUT = PROJ + '/reviews/work_r3'


def stats(path, basePath):
    im = Image.open(path)
    print('==', path.split('/')[-2] + '/' + path.split('/')[-1], im.size, im.mode)
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    print('  alpha: zero %.3f  full %.3f  semi %.4f' % ((al == 0).mean(), (al == 255).mean(),
                                                     ((al > 0) & (al < 255)).mean()))
    rgbUnder0 = a[al == 0][:, :3]
    if len(rgbUnder0):
        print('  rgb max under alpha0:', rgbUnder0.max())
    mask = al >= 128
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    order = np.argsort(-sizes)
    print('  components a>=128:', n, 'largest', [int(s) for s in sizes[order[:5]]])
    small = sizes[sizes < 2000]
    print('  stray comps (<2000px): count %d, px %d' % (len(small), int(small.sum())))
    lo = (al > 0) & (al < 128)
    lab2, n2 = ndimage.label(al > 0)
    sizes2 = ndimage.sum(al > 0, lab2, range(1, n2 + 1))
    print('  components a>0:', n2, 'small(<2000) px', int(sizes2[sizes2 < 2000].sum()))
    # speck map: alpha>0 components not the largest
    big = order[0] + 1
    specks = (al > 0) & ~ndimage.binary_dilation(lab == big, iterations=6)
    print('  alpha>0 px away (>6px) from main body: %d' % specks.sum())
    vis = np.zeros(al.shape + (3,), np.uint8)
    vis[mask] = (90, 90, 90)
    vis[specks] = (255, 0, 0)
    if basePath:
        b = np.array(Image.open(basePath).convert('RGBA'))[..., 3]
        bm = b >= 128
        if bm.shape == mask.shape:
            iou = (bm & mask).sum() / (bm | mask).sum()
            print('  IoU vs base (a>=128): %.4f   base semi %.4f' % (iou, ((b > 0) & (b < 255)).mean()))
            vis[bm & ~mask] = (0, 160, 255)
            vis[mask & ~bm] = (255, 200, 0)
        else:
            print('  base shape differs', bm.shape)
    Image.fromarray(vis).save(OUT + '/mask_' + path.split('/')[-2] + '_' + path.split('/')[-1])


for v in ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']:
    stats(PROJ + '/' + v, BASE + '/' + v)
for v in ['01_front.png', '02_back.png', '03_left.png', '04_right.png']:
    stats(HEAD + '/' + v, HEADBASE + '/' + v)
