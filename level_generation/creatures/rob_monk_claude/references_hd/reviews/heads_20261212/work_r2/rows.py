import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'

b = np.array(Image.open(BASE + '01_front.png').convert('RGB')).astype(int)
a = np.array(Image.open(A + '01_front.png').convert('RGB')).astype(int)
c = np.array(Image.open(C + '01_front.png').convert('RGB')).astype(int)
bl = b.mean(-1)
# clay mask = bright (>180) pixels
for y in range(440, 760, 10):
    row = bl[y]
    mask = np.where(row > 175)[0]
    mask = mask[(mask > 420) & (mask < 830)]
    # C piping: bright yellow (r>200,g>150,b<90) and blindfold white (all > 170)
    cr = c[y]
    pip = np.where((cr[:, 0] > 190) & (cr[:, 1] > 140) & (cr[:, 2] < 80))[0]
    pip = pip[(pip > 420) & (pip < 830)]
    white = np.where((cr.min(-1) > 150))[0]
    white = white[(white > 420) & (white < 830)]
    # base row grey profile coarse
    prof = ''.join('#' if v > 175 else ('+' if v > 110 else ('.' if v > 70 else ' ')) for v in row[440:820:6])
    print(y, 'mask', (mask.min(), mask.max()) if len(mask) else None,
          'white', (white.min(), white.max()) if len(white) else None,
          'pip', list(pip[:3]) + ['..'] + list(pip[-3:]) if len(pip) else None)
    print('    ', prof)
