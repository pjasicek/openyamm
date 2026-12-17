import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

H = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r1/'
for tier, d in (('A', H), ('C', H + 'tier_c/')):
    for v in ('01_front', '02_back', '03_left', '04_right'):
        im = Image.open(d + v + '.png').convert('RGBA')
        arr = np.array(im).astype(float)
        m = arr[:, :, 3] > 250
        inner = ndimage.binary_erosion(m, iterations=6)
        L = arr[:, :, :3].mean(axis=2)
        med = np.array(im.convert('L').filter(ImageFilter.MedianFilter(7))).astype(float)
        diff = np.abs(L - med)
        specks = inner & (diff > 55)
        lab, n = ndimage.label(specks)
        sizes = ndimage.sum(specks, lab, range(1, n + 1)) if n else []
        small = int((np.array(sizes) <= 6).sum()) if n else 0
        # near-black blotches inside the interior (for non-front views)
        black = inner & (arr[:, :, :3].max(axis=2) < 25)
        blab, bn = ndimage.label(black)
        bs = ndimage.sum(black, blab, range(1, bn + 1)) if bn else []
        big = [(int(s), tuple(int(c) for c in ndimage.center_of_mass(black, blab, i + 1))[::-1])
               for i, s in enumerate(bs) if s >= 20]
        print(tier, v, 'isolated specks(<=6px)', small, 'black blobs>=20px', len(big), big[:6])
