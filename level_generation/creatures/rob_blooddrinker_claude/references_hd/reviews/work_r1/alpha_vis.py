import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
NEW = ROOT + 'rob_blooddrinker_claude/references_hd/'
BASE = ROOT + 'mm8_m468_claude/references_hd/'
WORK = NEW + 'reviews/work_r1/'

for tag, d, v in [('new', NEW, '00_three_quarter'), ('base', BASE, '00_three_quarter'), ('new', NEW, '02_back'),
                  ('new', NEW, '01_front')]:
    a = np.array(Image.open(d + v + '.png').convert('RGBA'))[..., 3].astype(float)
    print(tag, v, 'hist', np.histogram(a, bins=[0, 1, 8, 32, 64, 128, 200, 250, 255, 256])[0])
    body = ndimage.binary_dilation(a > 200, iterations=6)
    halo = (a > 0) & ~body
    print('  nonzero alpha outside body+6px:', int(halo.sum()), 'max alpha there', a[halo].max() if halo.any() else 0,
          'px with a>=32 there', int(((a >= 32) & ~body).sum()))
    vis = (np.clip(a / 255.0, 0, 1) ** 0.25 * 255).astype(np.uint8)
    Image.fromarray(vis).save(WORK + f'alpha_boost_{tag}_{v}.png')
