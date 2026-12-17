import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r2/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
VIEWS = ['01_front', '02_back', '03_left', '04_right']


def load(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.int32)


for v in VIEWS:
    b = load(BASE + v + '.png')
    ba = b[..., 3] > 127
    for tag, d in (('A', A), ('C', C)):
        im = load(d + v + '.png')
        ia = im[..., 3] > 127
        inter = (ba & ia).sum()
        uni = (ba | ia).sum()
        outside = (ia & ~ba).sum()
        holes = (ba & ~ia).sum()
        partial = ((im[..., 3] > 8) & (im[..., 3] < 247)).sum()
        bpartial = ((b[..., 3] > 8) & (b[..., 3] < 247)).sum()
        adiff = np.abs(im[..., 3] - b[..., 3])
        # colour of fully transparent px
        tr = im[..., 3] == 0
        rgb_tr = im[..., :3][tr].mean(axis=0) if tr.any() else None
        # edge pixels: bright halo check (opaque edge ring)
        er = ia & ~ndimage.binary_erosion(ia, iterations=2)
        ring = im[..., :3][er].mean(axis=0)
        inner = im[..., :3][ndimage.binary_erosion(ia, iterations=6) & ~ndimage.binary_erosion(ia, iterations=12)].mean(axis=0)
        print(f'{tag} {v}: IoU {inter / uni:.5f} outside {outside} holes {holes} '
              f'alphadiff>8 {(adiff > 8).sum()} partial {partial}/{bpartial} ring {ring.round()} inner {inner.round()}')
        # overlay: base edges onto paint
        bg = np.asarray(Image.open(BASE + v + '.png').convert('L').filter(ImageFilter.FIND_EDGES)).astype(np.int32)
        bg = bg * (b[..., 3] > 0)
        rgb = im[..., :3].copy()
        rgb[im[..., 3] < 128] = 60
        m = bg > 40
        rgb[m] = [0, 255, 255]
        Image.fromarray(rgb.astype(np.uint8)).save(W + f'edges_{tag}_{v}.png')
