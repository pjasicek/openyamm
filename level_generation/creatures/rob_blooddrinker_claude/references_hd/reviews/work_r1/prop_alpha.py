import numpy as np
from PIL import Image
from scipy import ndimage

D = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude/references_hd/'
WORK = D + 'reviews/work_r1/'
for v in ['00_three_quarter', '01_front', '02_back']:
    im = np.array(Image.open(D + 'prop_wings/' + v + '.png').convert('RGBA'))
    a = im[..., 3].astype(float)
    print(v, 'hist', np.histogram(a, bins=[0, 1, 8, 32, 64, 128, 200, 250, 255, 256])[0])
    body = ndimage.binary_dilation(a > 200, iterations=6)
    halo = (a > 0) & ~body
    print('  outside body+6:', int(halo.sum()), 'max', a[halo].max() if halo.any() else 0)
    # fringe colour: semi-transparent edge pixels brightness
    edge = (a > 16) & (a < 200)
    print('  edge px', int(edge.sum()), 'mean rgb', im[..., :3][edge].mean(axis=0).round(1))
    bg = Image.new('RGBA', (im.shape[1], im.shape[0]), (40, 160, 40, 255))
    Image.alpha_composite(bg, Image.fromarray(im)).convert('RGB').save(WORK + f'prop_on_green_{v}.png')
