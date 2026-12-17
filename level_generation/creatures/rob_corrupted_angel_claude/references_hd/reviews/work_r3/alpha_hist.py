import numpy as np
from PIL import Image

PROJ = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/v2'
HEADBASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m150_v2'

for p in [PROJ + '/01_front.png', BASE + '/01_front.png', PROJ + '/head/01_front.png', HEADBASE + '/01_front.png']:
    a = np.array(Image.open(p).convert('RGBA'))
    al = a[..., 3]
    h = np.bincount(al.ravel(), minlength=256)
    print(p.split('/')[-3:], 'max', al.max(), 'top values', [(int(v), int(h[v])) for v in np.argsort(-h)[:6]])
    print('   a in 1..63: %d  64..191: %d  192..254: %d' % (((al > 0) & (al < 64)).sum(),
                                                         ((al >= 64) & (al < 192)).sum(),
                                                         ((al >= 192) & (al < 255)).sum()))

l = np.array(Image.open(PROJ + '/head/03_left.png').convert('RGBA')).astype(int)
r = np.array(Image.open(PROJ + '/head/04_right.png').convert('RGBA')).astype(int)
print('head 03 vs mirrored 04 mean abs diff RGB', np.abs(l[..., :3] - r[:, ::-1, :3]).mean(),
      'alpha', np.abs(l[..., 3] - r[:, ::-1, 3]).mean())
print('head 03 vs 04 (no mirror) RGB diff', np.abs(l[..., :3] - r[..., :3]).mean())
bl = np.array(Image.open(HEADBASE + '/03_left.png').convert('RGBA')).astype(int)
br = np.array(Image.open(HEADBASE + '/04_right.png').convert('RGBA')).astype(int)
print('base head 03 vs mirrored 04 RGB', np.abs(bl[..., :3] - br[:, ::-1, :3]).mean())
