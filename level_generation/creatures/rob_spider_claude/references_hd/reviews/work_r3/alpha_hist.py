from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd')
for n in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    al = np.array(Image.open(HD / (n + '.png')).convert('RGBA'))[..., 3]
    h = np.bincount(al.ravel(), minlength=256)
    print(n, 'max', al.max(), 'top values', [(v, h[v]) for v in np.argsort(h)[::-1][:6]])
    core = al >= 200
    lab, num = ndimage.label(core)
    sizes = ndimage.sum(core, lab, range(1, num + 1))
    print('  components a>=200:', num, 'largest', sorted(sizes.astype(int))[::-1][:5])
    halo = (al > 8) & (al < 200)
    dist = ndimage.distance_transform_edt(~core)
    far = halo & (dist > 6)
    print('  halo px >6 px from core:', far.sum(), 'max dist', dist[halo].max() if halo.any() else 0)
