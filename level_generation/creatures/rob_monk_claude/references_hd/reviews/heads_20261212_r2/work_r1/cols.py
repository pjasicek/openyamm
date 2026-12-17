import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'

b = np.array(Image.open(BASE + '01_front.png').convert('RGB')).astype(int)
a = np.array(Image.open(A + '01_front.png').convert('RGB')).astype(int)
c = np.array(Image.open(C + '01_front.png').convert('RGB')).astype(int)
for x in (595, 620, 645):
    print('x', x)
    for y in range(418, 462, 2):
        print('  ', y, 'base', b[y, x].mean().round(), 'A', tuple(a[y, x]), 'C', tuple(c[y, x]))
# rows: horizontal profiles of base luminance at y=480,500,520,540 for brim band
for y in (470, 490, 510, 530, 550):
    row = b[y, 440:800].mean(axis=1).round().astype(int)
    print('y', y, 'base L every 4px from 440:', list(row[::4]))
    crow = c[y, 440:800]
    print('      C RGB every 8px:', [tuple(v) for v in crow[::8]])
