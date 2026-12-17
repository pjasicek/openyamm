import numpy as np
from PIL import Image
from scipy import ndimage

P = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/'
B = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/v2/'
for path in [P + '00_three_quarter.png', B + '00_three_quarter.png', P + 'head/01_front.png',
             P + '03_left.png']:
    a = np.array(Image.open(path).convert('RGBA'))
    al = a[..., 3]
    h = np.bincount(al.ravel(), minlength=256)
    print(path.split('creatures/')[1])
    print('  top alpha values', [(int(i), int(h[i])) for i in np.argsort(h)[::-1][:6]])
    m = al > 127
    core = ndimage.binary_erosion(m, iterations=6)
    print('  interior alpha min/median', al[core].min(), np.median(al[core]))
    # weak px far from figure
    dist = ndimage.distance_transform_edt(~m)
    weak = (al > 0) & ~m
    print('  weak px >20px from figure', int((weak & (dist > 20)).sum()), 'max alpha there',
          int(al[weak & (dist > 20)].max()) if (weak & (dist > 20)).any() else 0)
    print('  weak px >5px', int((weak & (dist > 5)).sum()))
