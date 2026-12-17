import numpy as np
from PIL import Image

H = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/tier_c/'
arr = np.array(Image.open(H + '02_back.png').convert('RGBA')).astype(int)
for name, (x0, x1, y0, y1) in (('left tip', (560, 610, 1080, 1125)), ('right tip', (665, 720, 1070, 1115)),
                               ('flap body', (450, 520, 950, 1000))):
    sub = arr[y0:y1, x0:x1]
    m = sub[:, :, 3] > 250
    px = sub[m][:, :3]
    purple = (px[:, 2] > px[:, 1] + 25) & (px[:, 2] > 60)
    print(name, 'mean', px.mean(axis=0).round(), 'purplish (B>G+25,B>60)', purple.sum(), 'of', len(px),
          'max B', px[:, 2].max())
