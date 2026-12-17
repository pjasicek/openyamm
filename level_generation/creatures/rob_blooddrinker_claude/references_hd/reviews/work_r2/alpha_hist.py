import numpy as np
from PIL import Image

import sys
R = sys.argv[1] if len(sys.argv) > 1 else "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude/references_hd/"
for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right', 'prop_wings/00_three_quarter',
          'prop_wings/01_front', 'prop_wings/02_back']:
    a = np.asarray(Image.open(R + v + '.png').convert('RGBA'))
    al = a[..., 3].astype(int)
    rgb_under0 = (a[..., :3].max(-1) > 10) & (al == 0)
    print(v, 'max', al.max(), 'a==0', int((al == 0).sum()), 'a1-8', int(((al > 0) & (al <= 8)).sum()),
          'a9-127', int(((al > 8) & (al <= 127)).sum()), 'a128-249', int(((al > 127) & (al < 250)).sum()),
          'a>=250', int((al >= 250).sum()), 'rgb_under_a0', int(rgb_under0.sum()))
