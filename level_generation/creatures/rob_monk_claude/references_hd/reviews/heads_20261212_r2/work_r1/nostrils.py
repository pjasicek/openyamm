import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'

for n, p in (('base', BASE), ('A', A), ('C', C)):
    img = np.array(Image.open(p + '01_front.png').convert('L')).astype(float)
    res = [n]
    for x0, x1 in ((598, 630), (630, 662)):
        sub = img[578:608, x0:x1]
        for pc in (2, 5):
            thr = np.percentile(sub, pc)
            yy, xx = np.where(sub <= thr)
            res.append((pc, round(x0 + xx.mean(), 1), round(578 + yy.mean(), 1)))
    # nose tip: brightest blob centroid in y 560-595 x 610-650
    sub = img[555:595, 605:655]
    thr = np.percentile(sub, 97)
    yy, xx = np.where(sub >= thr)
    res.append(('tip', round(605 + xx.mean(), 1), round(555 + yy.mean(), 1)))
    print(*res)
