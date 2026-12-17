import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
A = ROOT + 'rob_eye_claude/references_hd/'
C = A + 'tier_c/'
BASE = ROOT + 'mm9_eye_claude/references_hd/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
WORK = A + 'reviews/work_r2/'

for v in VIEWS:
    for tag, d in (('A', A), ('C', C), ('base', BASE)):
        a = np.array(Image.open(d + v + '.png').convert('RGBA'))
        al = a[..., 3]
        solid = al > 127
        filled = ndimage.binary_fill_holes(solid)
        interior = ndimage.binary_erosion(filled, iterations=6)
        near = ndimage.binary_dilation(solid, iterations=12)
        far_vis = (al > 0) & ~near
        far_vis8 = (al > 8) & ~near
        hist = np.percentile(al[interior], [1, 5, 50])
        inner_low = int((interior & (al < 250)).sum())
        print(f'{v} {tag}: interior alpha p1/p5/p50 {hist}, interior px a<250 {inner_low}, '
              f'far(>12px) alpha>0 {int(far_vis.sum())} alpha>8 {int(far_vis8.sum())} '
              f'max far alpha {int(al[far_vis].max()) if far_vis.any() else 0}, holes {int((filled & ~solid).sum())}')
