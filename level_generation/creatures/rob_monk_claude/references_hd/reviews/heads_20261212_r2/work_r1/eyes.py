import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
la = np.array(Image.open(A + '01_front.png').convert('RGB')).astype(float)
lb = np.array(Image.open(BASE + '01_front.png').convert('L')).astype(float)
# A iris: brownish, darker than skin; find pupil = darkest small blob in narrow window
for x0, x1 in ((550, 600), (665, 715)):
    sub = la[487:510, x0:x1].mean(axis=2)
    thr = np.percentile(sub, 4)
    yy, xx = np.where(sub <= thr)
    print('A pupil', round(x0 + xx.mean(), 1), round(487 + yy.mean(), 1))
# base eyeball bump: the light eyeball inside socket outline; socket edges from gradient
for x0, x1 in ((545, 610), (660, 725)):
    sub = lb[480:515, x0:x1]
    # eyeball region in clay: the brighter oval enclosed by dark rim; centroid of pixels > 90th pct
    gy, gx = np.gradient(sub)
    g = np.hypot(gx, gy)
    thr = np.percentile(g, 92)
    yy, xx = np.where(g >= thr)
    print('base socket rim centroid', round(x0 + xx.mean(), 1), round(480 + yy.mean(), 1),
          'x range', x0 + xx.min(), x0 + xx.max(), 'y range', 480 + yy.min(), 480 + yy.max())
# C blindfold vertical extent at centre columns
lc = np.array(Image.open(C + '01_front.png').convert('RGB')).astype(float)
for x in (570, 690):
    col = lc[440:600, x]
    wh = np.where((col.min(axis=1) > 120) & ((col.max(axis=1) - col.min(axis=1)) < 50))[0]
    print('C blindfold whitish rows at x', x, 440 + wh.min(), 440 + wh.max())
