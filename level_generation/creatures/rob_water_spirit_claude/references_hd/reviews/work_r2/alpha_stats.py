import sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
BASE = ROOT + 'mm7_m282_claude/references_hd/'
PRJ = ROOT + 'rob_water_spirit_claude/references_hd/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': PRJ, 'B': PRJ + 'tier_b/', 'C': PRJ + 'tier_c/'}


def mask_of(path):
    im = Image.open(path)
    a = np.array(im.convert('RGBA'))
    return im, a


def base_mask(view):
    im, a = mask_of(BASE + view + '.png')
    if im.mode == 'RGBA' and a[..., 3].min() < 255:
        return a[..., 3] > 127, 'alpha'
    return None, im.mode


for view in VIEWS:
    bm, how = base_mask(view)
    print(view, 'base', how, None if bm is None else bm.mean())
    for t, d in TIERS.items():
        im, a = mask_of(d + view + '.png')
        al = a[..., 3]
        h, w = al.shape
        m = al > 127
        semi = (al > 0) & (al < 255)
        lab, n = ndimage.label(al > 0)
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1)) if n else []
        big = int(np.argmax(sizes)) + 1 if n else 0
        stray = int(sum(s for i, s in enumerate(sizes) if i + 1 != big))
        nstray = int(sum(1 for i, s in enumerate(sizes) if i + 1 != big))
        ys, xs = np.nonzero(m)
        bbox = (xs.min(), ys.min(), xs.max(), ys.max())
        # halo: bright pixels on the edge ring
        er = m & ~ndimage.binary_erosion(m, iterations=2)
        rgb = a[..., :3].astype(int)
        lum = rgb.mean(axis=2)
        edge_bright = (lum[er] > 200).mean() if er.any() else 0
        zero_rgb = rgb[al == 0].max() if (al == 0).any() else -1
        iou = ''
        if bm is not None:
            iou = '%.3f' % ((bm & m).sum() / (bm | m).sum())
        print(f'  {t} {im.size} mode={im.mode} semi={semi.sum()} comps={n} stray_px={stray} stray_n={nstray} '
              f'bbox={bbox} margins=({bbox[0]},{bbox[1]},{w-1-bbox[2]},{h-1-bbox[3]}) edge_white={edge_bright:.3f} '
              f'rgb_under_a0_max={zero_rgb} iou_base={iou}')
