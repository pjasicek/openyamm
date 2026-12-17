import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
BASE = ROOT + 'rise_of_baa/work_l1/head_bases/rob_monk_hood/01_front.png'
A = ROOT + 'rob_monk_claude/references_hd/head/01_front.png'
C = ROOT + 'rob_monk_claude/references_hd/head/tier_c/01_front.png'


def lum(p):
    a = np.array(Image.open(p).convert('RGB')).astype(float)
    return a.mean(axis=2)


def darkest_row(l, x0, x1, y0, y1):
    prof = l[y0:y1, x0:x1].mean(axis=1)
    return y0 + int(np.argmin(prof)), prof.min()


def darkest_col(l, x0, x1, y0, y1):
    prof = l[y0:y1, x0:x1].mean(axis=0)
    return x0 + int(np.argmin(prof))


for name, p in (('base', BASE), ('A', A), ('C', C)):
    l = lum(p)
    nl = darkest_row(l, 600, 612, 570, 610)
    nr = darkest_row(l, 638, 650, 570, 610)
    lip = darkest_row(l, 600, 660, 625, 665)
    print(name, 'nostril rows L', nl, 'R', nr, 'lip seam row', lip)
    print('   nostril cols', darkest_col(l, 595, 625, 580, 600), darkest_col(l, 625, 660, 580, 600))
    # eye pupils (A/base only meaningful)
    for ex0, ex1 in ((545, 600), (660, 715)):
        sub = l[480:515, ex0:ex1]
        y, x = np.unravel_index(np.argmin(sub), sub.shape)
        print('   eye darkest', ex0 + x, 480 + y)
