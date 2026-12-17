import numpy as np
from PIL import Image

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/'
for root, tag in ((HD, 'new'), (BASE, 'base')):
    for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
        im = np.array(Image.open(root + v + '.png').convert('RGBA'))
        a = im[..., 3]
        vals, cnt = np.unique(a, return_counts=True)
        top = sorted(zip(cnt, vals), reverse=True)[:5]
        low = ((a > 0) & (a < 32))
        ys, xs = np.nonzero(low)
        # low-alpha pixels far from the opaque body: distance proxy via dilation-free bbox
        print(tag, v, 'top alpha values', [(int(vv), int(c)) for c, vv in top],
              'low-alpha px', int(low.sum()), 'max rgb of low', int(im[..., :3][low].max()) if low.any() else 0)
