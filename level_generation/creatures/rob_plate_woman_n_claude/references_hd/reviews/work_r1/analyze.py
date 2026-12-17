import os
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd'
OUT = os.path.join(ROOT, 'reviews/work_r1')
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': ROOT, 'B': os.path.join(ROOT, 'tier_b'), 'C': os.path.join(ROOT, 'tier_c')}

masks = {}
for t, d in TIERS.items():
    for v in VIEWS:
        im = Image.open(os.path.join(d, v + '.png'))
        a = np.array(im.convert('RGBA'))
        al = a[..., 3]
        m = al > 128
        ys, xs = np.nonzero(m)
        partial = np.count_nonzero((al > 0) & (al < 255))
        border = np.concatenate([al[0], al[-1], al[:, 0], al[:, -1]])
        # light halo: semi-transparent pixels that are bright
        semi = (al > 10) & (al < 200)
        bright = semi & (a[..., :3].mean(axis=2) > 200)
        print(f'{t} {v}: size={im.size} mode={im.mode} bbox x[{xs.min()},{xs.max()}] y[{ys.min()},{ys.max()}] '
              f'h={ys.max()-ys.min()} partial={partial} borderMax={border.max()} brightSemi={np.count_nonzero(bright)} '
              f'opaqueFrac={m.mean():.3f}')
        masks[(t, v)] = m

# overlay tier silhouettes against tier A per view: red = A only, green = tier only, white = both
for t in ('B', 'C'):
    for v in VIEWS:
        a = masks[('A', v)]
        b = masks[(t, v)]
        img = np.zeros(a.shape + (3,), np.uint8)
        img[a & b] = 200
        img[a & ~b] = (255, 0, 0)
        img[~a & b] = (0, 255, 0)
        Image.fromarray(img).save(os.path.join(OUT, f'overlay_{t}_{v}.png'))
        iou = (a & b).sum() / (a | b).sum()
        print(f'overlay A vs {t} {v}: IoU={iou:.3f} Aonly={(a & ~b).sum()} {t}only={(~a & b).sum()}')

# side views: left vs mirrored right, per tier
for t in TIERS:
    l = masks[(t, '03_left')]
    r = masks[(t, '04_right')][:, ::-1]
    img = np.zeros(l.shape + (3,), np.uint8)
    img[l & r] = 200
    img[l & ~r] = (255, 0, 0)
    img[~l & r] = (0, 255, 0)
    Image.fromarray(img).save(os.path.join(OUT, f'sides_{t}_left_vs_mirrored_right.png'))
    f = masks[(t, '01_front')]
    bk = masks[(t, '02_back')][:, ::-1]
    img = np.zeros(f.shape + (3,), np.uint8)
    img[f & bk] = 200
    img[f & ~bk] = (255, 0, 0)
    img[~f & bk] = (0, 255, 0)
    Image.fromarray(img).save(os.path.join(OUT, f'frontback_{t}_front_vs_mirrored_back.png'))
