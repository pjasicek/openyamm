import os
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude/references_hd'
WORK = os.path.join(ROOT, 'reviews', 'work_r1')
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for n in names:
    a = np.array(Image.open(os.path.join(ROOT, n + '.png')).convert('RGBA'))[:, :, 3].astype(int)
    h, w = a.shape
    vals, cnt = np.unique(a, return_counts=True)
    print(n, 'alpha max', a.max(), 'top values', list(zip(vals[-3:], cnt[-3:])))
    for thr in (1, 16, 64):
        ys, xs = np.nonzero(a >= thr)
        print('  thr', thr, 'x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
    # row-wise width at top rows
    print('  edge rows alpha sums: row0', int(a[0].sum()), 'row1', int(a[1].sum()), 'last', int(a[-1].sum()),
          'col0', int(a[:, 0].sum()), 'colLast', int(a[:, -1].sum()))
    # body height/width solid
    ys, xs = np.nonzero(a > 128)
    print('  solid h', ys.max() - ys.min(), 'w', xs.max() - xs.min())
    # rider head top region crop to inspect spike
    im = Image.open(os.path.join(ROOT, n + '.png')).convert('RGBA')
    top = ys.min()
    cx = int(xs[ys == top].mean())
    im.crop((max(cx - 150, 0), 0, cx + 150, 200)).save(os.path.join(WORK, n + '_top.png'))
