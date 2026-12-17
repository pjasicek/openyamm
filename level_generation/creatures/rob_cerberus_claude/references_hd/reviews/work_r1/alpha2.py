import numpy as np
from PIL import Image
from scipy import ndimage

NEW = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/'
OUT = NEW + 'reviews/work_r1/'
for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.asarray(Image.open(NEW + v + '.png').convert('RGBA'))[..., 3].astype(int)
    fg = a > 127
    print(v, 'alpha max', a.max(), 'percentiles of fg alpha', np.percentile(a[fg], [1, 50, 99]))
    lab, cnt = ndimage.label(a > 0)
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, cnt + 1))
    order = np.argsort(sizes)[::-1]
    print('  a>0 components', cnt, 'largest', int(sizes[order[0]]), 'others total', int(sizes.sum() - sizes[order[0]]))
    # speckle: pixels with 0<a<=20 far from main body (distance > 10px)
    dist = ndimage.distance_transform_edt(~fg)
    far = (a > 0) & (dist > 12)
    print('  alpha>0 pixels >12px from body: %d, max alpha there %d' % (far.sum(), a[far].max() if far.any() else 0))
    vis = np.zeros(a.shape, np.uint8)
    vis[a > 0] = 80
    vis[far] = 255
    vis[fg] = 160
    Image.fromarray(vis).save(OUT + v + '_alpha_map.png')
