import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
b = np.asarray(Image.open(BASE + '01_front.png').convert('RGB')).astype(np.int32)
for y in (450, 470, 490, 510, 530, 560, 600, 650, 700):
    row = b[y, 440:800:6]
    print(y, ' '.join(f'{int(p[0]-p[2]):3d}' for p in row))
