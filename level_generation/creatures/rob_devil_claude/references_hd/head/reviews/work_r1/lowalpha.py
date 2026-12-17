import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, label

D = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/references_hd/head/'
for n in ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']:
    al = np.array(Image.open(D + n + '.png').convert('RGBA'))[..., 3]
    inner = binary_erosion(al > 0, iterations=4)
    low = inner & (al < 230)
    lab, k = label(low)
    print(n, 'interior alpha<230 px', low.sum(), 'blobs', k)
    for i in range(1, min(k, 5) + 1):
        ys, xs = np.nonzero(lab == i)
        print('   blob', i, len(ys), 'at', int(xs.mean()), int(ys.mean()))
    # holes: fully transparent regions enclosed by figure
    from scipy.ndimage import binary_fill_holes
    holes = binary_fill_holes(al > 0) & (al == 0)
    print('   enclosed transparent px', holes.sum())
