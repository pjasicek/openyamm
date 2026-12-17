import sys
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd/'
OUT = ROOT + 'reviews/work_r1/'
names = sys.argv[1:]
for n in names:
    im = Image.open(ROOT + n).convert('RGBA')
    a = np.array(im)
    al = a[..., 3]
    tot = al.size
    semi = ((al > 0) & (al < 250)).sum()
    nz = (al > 0).sum()
    # components of low-alpha stray pixels
    print(n, 'nonzero %.2f%%' % (100 * nz / tot), 'semi %.2f%%' % (100 * semi / tot),
          'alpha hist', np.histogram(al, bins=[0, 1, 32, 128, 250, 256])[0].tolist())
    # edge touch
    print('  edges: top', (al[0] > 0).sum(), 'bottom', (al[-1] > 0).sum(), 'left', (al[:, 0] > 0).sum(),
          'right', (al[:, -1] > 0).sum())
    for bg, tag in (((150, 150, 150), 'grey'), ((255, 0, 255), 'mag')):
        b = Image.new('RGBA', im.size, bg + (255,))
        b.alpha_composite(im)
        b.convert('RGB').save(OUT + n.replace('/', '_').replace('.png', '_' + tag + '.png'))
    Image.fromarray(al).save(OUT + n.replace('/', '_').replace('.png', '_alpha.png'))
