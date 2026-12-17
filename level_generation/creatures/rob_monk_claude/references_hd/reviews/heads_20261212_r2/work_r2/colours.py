import numpy as np
from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r2/'
R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
H = R + 'head/'


def arr(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(float)


# piping colour in head C front vs body C front
for name, p in (('head C 01', H + 'tier_c/01_front.png'), ('body C 01', R + 'tier_c/01_front.png'),
                ('head C 04', H + 'tier_c/04_right.png')):
    a = arr(p)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    gold = (al > 200) & (r > 170) & (g > 130) & (b < 90) & (g > 0.7 * r)
    print(name, 'gold px', int(gold.sum()), 'mean', a[..., :3][gold].mean(axis=0).round())

# hood ramp: head back view rows vs body back view hood rows (normalised height)
for tag, hp, bp in (('A', H + '02_back.png', R + '02_back.png'), ('C', H + 'tier_c/02_back.png', R + 'tier_c/02_back.png')):
    h = arr(hp)
    ys = np.where(h[..., 3].max(axis=1) > 200)[0]
    out = []
    for f in (0.1, 0.3, 0.5, 0.7, 0.85):
        y = int(ys.min() + f * (ys.max() - ys.min()))
        row = h[y - 3:y + 3]
        m = row[..., 3] > 200
        out.append(row[..., :3][m].mean(axis=0).round().astype(int).tolist())
    print(tag, 'head back ramp (10,30,50,70,85%):', out)
    bdy = arr(bp)
    ys = np.where(bdy[..., 3].max(axis=1) > 200)[0]
    top = ys.min()
    out = []
    for dy in (20, 60, 100, 150, 200, 250):
        y = top + dy
        row = bdy[y - 3:y + 3]
        m = row[..., 3] > 200
        xs = np.where(m.any(axis=0))[0]
        cx = int(xs.mean())
        sub = row[:, cx - 40:cx + 40]
        mm = sub[..., 3] > 200
        out.append(sub[..., :3][mm].mean(axis=0).round().astype(int).tolist())
    print(tag, 'body back hood centre rows +20..+250:', out)

# C back flap tips: hue check
c = arr(H + 'tier_c/02_back.png')
for (x0, y0, x1, y1) in ((540, 1060, 610, 1125), (660, 1060, 740, 1115), (500, 950, 560, 1000)):
    sub = c[y0:y1, x0:x1]
    m = sub[..., 3] > 200
    px = sub[..., :3][m]
    bluish = (px[:, 2] > px[:, 1] + 10).mean()
    print('C back box', (x0, y0, x1, y1), 'mean', px.mean(axis=0).round(), 'frac B>G+10', round(float(bluish), 3))
# whole C views: blue-dominant px
for v in ('01_front', '02_back', '03_left', '04_right'):
    a = arr(H + 'tier_c/' + v + '.png')
    m = a[..., 3] > 200
    px = a[..., :3][m]
    bl = (px[:, 2] > px[:, 0] + 5) & (px[:, 2] > px[:, 1] + 5)
    print('C', v, 'blue-dominant px', int(bl.sum()))
    # near-black opaque
    print('   near-black (<25) frac', round(float((px.max(axis=1) < 25).mean()), 4))
for v in ('01_front', '02_back', '03_left', '04_right'):
    a = arr(H + v + '.png')
    m = a[..., 3] > 200
    px = a[..., :3][m]
    print('A', v, 'mean', px.mean(axis=0).round(), 'near-black frac', round(float((px.max(axis=1) < 25).mean()), 4))
