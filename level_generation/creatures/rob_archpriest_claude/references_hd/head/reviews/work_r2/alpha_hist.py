from PIL import Image
import numpy as np

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/head/'
W = R + 'reviews/work_r2/'
for name in ['01_front', '02_back', '03_left', '04_right']:
    im = Image.open(R + name + '.png')
    print(name, im.mode)
    a = np.array(im.convert('RGBA'))[:, :, 3]
    h = np.bincount(a.ravel(), minlength=256)
    bins = [(0, 0), (1, 15), (16, 127), (128, 239), (240, 254), (255, 255)]
    print(' ', [(lo, hi, int(h[lo:hi + 1].sum())) for lo, hi in bins])
    # semi-transparent interior inside the face region: alpha < 200 in central columns
    # enclosed low-alpha pixels (<128) per row between first and last >=200
    hole = np.zeros_like(a, dtype=bool)
    for y in range(a.shape[0]):
        row = np.nonzero(a[y] >= 200)[0]
        if len(row) == 0:
            continue
        hole[y, row[0]:row[-1] + 1] = a[y, row[0]:row[-1] + 1] < 128
    ys, xs = np.nonzero(hole)
    print('  enclosed alpha<128 px', len(xs))
    vis = np.zeros(a.shape + (3,), dtype=np.uint8)
    vis[..., 1] = (a >= 250) * 120
    vis[..., 0] = ((a > 0) & (a < 250)) * 255
    vis[hole] = (255, 255, 0)
    Image.fromarray(vis).save(W + name + '_alpha_map.png')
