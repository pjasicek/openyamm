import numpy as np
from PIL import Image

root = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude/references_hd/'
out = root + 'reviews/work_r2/'
for name in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(root + name + '.png').convert('RGBA'))
    al = a[:, :, 3].astype(int)
    print(name, 'max', al.max(), 'n255', int((al == 255).sum()), 'n>=250', int((al >= 250).sum()),
          'n1-15', int(((al > 0) & (al < 16)).sum()), 'n16-127', int(((al >= 16) & (al < 128)).sum()),
          'n128-249', int(((al >= 128) & (al < 250)).sum()))
    # rows/cols closest to edges with alpha>=128
    s = al >= 128
    rows = np.where(s.any(axis=1))[0]
    cols = np.where(s.any(axis=0))[0]
    print('   solid rows', rows.min(), rows.max(), 'cols', cols.min(), cols.max())
    # haze: alpha 1-15 pixels far from figure fraction of canvas
    # crop top and bottom strips for a look, composited on mid grey and on white
    for bg, tag in [((128, 128, 128), 'grey'), ((255, 255, 255), 'white')]:
        rgb = a[:, :, :3].astype(float)
        f = (a[:, :, 3:4] / 255.0)
        comp = rgb * f + np.array(bg) * (1 - f)
        Image.fromarray(comp.astype(np.uint8)).save(out + 'comp_' + tag + '_' + name + '.png')
    # boosted alpha view to show haze
    boost = np.clip(al * 40, 0, 255).astype(np.uint8)
    Image.fromarray(boost).save(out + 'alphaboost_' + name + '.png')
