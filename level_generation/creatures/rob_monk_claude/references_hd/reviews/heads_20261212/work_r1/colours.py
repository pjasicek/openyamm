import numpy as np
from PIL import Image

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
OUT = R + 'reviews/heads_20261212/work_r1/'


def bands(path, x0, x1, y0, y1, n=5, excl_box=None):
    arr = np.array(Image.open(path).convert('RGBA')).astype(int)
    print(path.split('references_hd/')[1], arr.shape[1], 'x', arr.shape[0])
    edges = np.linspace(y0, y1, n + 1).astype(int)
    for i in range(n):
        sub = arr[edges[i]:edges[i + 1], x0:x1].reshape(-1, 4)
        ok = (sub[:, 3] > 200) & (sub[:, :3].max(axis=1) > 25)
        if excl_box is not None:
            ys, xs = np.mgrid[edges[i]:edges[i + 1], x0:x1]
            ys = ys.ravel()
            xs = xs.ravel()
            ex = (xs >= excl_box[0]) & (xs < excl_box[2]) & (ys >= excl_box[1]) & (ys < excl_box[3])
            ok &= ~ex
        med = np.median(sub[ok][:, :3], axis=0) if ok.any() else None
        print('   band', edges[i], edges[i + 1], 'median', med, 'n', int(ok.sum()))


# body hood (front), body master 1024x1536 assumed; hood top ~20 .. cowl ~250
for t in ('', 'tier_c/'):
    bands(R + t + '01_front.png', 420, 610, 15, 260, n=4, excl_box=(455, 90, 575, 270))
    bands(R + t + '03_left.png', 400, 660, 20, 260, n=4)
    bands(R + 'head/' + t + '01_front.png', 340, 915, 125, 1125, n=6, excl_box=(460, 430, 800, 960))
    bands(R + 'head/' + t + '03_left.png', 190, 1060, 125, 1115, n=6)
    bands(R + 'head/' + t + '02_back.png', 300, 950, 125, 1125, n=6)
