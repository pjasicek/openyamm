from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
for p in [ROOT / '01_front.png', ROOT / 'raw/pre_haze/01_front.png', ROOT / 'tier_c/01_front.png',
          ROOT / 'head/01_front.png']:
    al = np.array(Image.open(p).convert('RGBA'))[..., 3]
    h, _ = np.histogram(al, bins=[0, 1, 32, 64, 128, 192, 240, 255, 256])
    print(p.relative_to(ROOT), 'bins [0],1-31,32-63,64-127,128-191,192-239,240-254,255:', h.tolist())
    # sample alpha in middle of torso
    print('  centre alpha', al[700, 512], al[400, 512], 'col 512 nonzero rows', np.count_nonzero(al[:, 512]))
