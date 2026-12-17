import numpy as np
from PIL import Image

D = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/references_hd/head/'
for n in ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']:
    al = np.array(Image.open(D + n + '.png').convert('RGBA'))[..., 3]
    vals, cnt = np.unique(al[al > 0], return_counts=True)
    top = sorted(zip(cnt, vals), reverse=True)[:6]
    print(n, 'top alpha values', [(int(v), int(c)) for c, v in top], 'center', al[627, 627], al[900, 627])
    # interior pixels with alpha < 250 (excluding within 3 px of edge)
    m = al > 0
    from scipy.ndimage import binary_erosion
    inner = binary_erosion(m, iterations=4)
    low = inner & (al < 250)
    print('   interior px', inner.sum(), 'interior alpha<250', low.sum(), 'min interior', al[inner].min())
