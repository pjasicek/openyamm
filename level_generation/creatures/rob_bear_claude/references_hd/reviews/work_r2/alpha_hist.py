import numpy as np
from PIL import Image

base = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd/'
for n in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(base + n + '.png').convert('RGBA'))[..., 3].astype(int)
    nz = a[a > 0]
    print(n, 'max', a.max(), 'pcts of a>0: p10 %d p50 %d p90 %d' % tuple(np.percentile(nz, [10, 50, 90])),
          'a>=250 frac of a>0 %.3f' % ((nz >= 250).mean()), 'a in 129..249 %.3f' % (((nz > 128) & (nz < 250)).mean()))
    # interior check: a row through the middle of the body
    ys, xs = np.nonzero(a > 128)
    cy = int((ys.min() + ys.max()) / 2)
    cx = int((xs.min() + xs.max()) / 2)
    print('   centre alpha', a[cy, cx], 'row min over opaque span', a[cy, xs.min() + 40:xs.max() - 40].min())
