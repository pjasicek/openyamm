import numpy as np
from PIL import Image

P = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/'
B = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/v2/'
HB = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m150_v2/'
views = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for d, bd, vs in [(P, B, views), (P + 'head/', HB, views[1:])]:
    for v in vs:
        a = np.array(Image.open(d + v + '.png').convert('RGBA'))
        b = np.array(Image.open(bd + v + '.png').convert('RGBA'))
        al = a[..., 3].astype(int)
        bl = b[..., 3].astype(int)
        vals, cnt = np.unique(al, return_counts=True)
        top = sorted(zip(cnt, vals), reverse=True)[:4]
        print(v, 'max', al.max(), 'top vals', [(int(x), int(c)) for c, x in top], 'alpha==base', (al == bl).mean(),
              'maxdiff', np.abs(al - bl).max())
        # faint pixels outside body: mean RGB
        f = (al > 0) & (al < 128)
        print('   faint px', int(f.sum()), 'mean alpha', al[f].mean() if f.any() else 0,
              'base faint px', int(((bl > 0) & (bl < 128)).sum()))
h3 = np.array(Image.open(P + 'head/03_left.png').convert('RGBA'))
h4 = np.array(Image.open(P + 'head/04_right.png').convert('RGBA'))
print('head 04 == mirror 03:', (h4 == h3[:, ::-1]).mean())
b3 = np.array(Image.open(HB + '03_left.png').convert('RGBA'))
b4 = np.array(Image.open(HB + '04_right.png').convert('RGBA'))
print('base head 04 == mirror 03:', (b4 == b3[:, ::-1]).mean())
