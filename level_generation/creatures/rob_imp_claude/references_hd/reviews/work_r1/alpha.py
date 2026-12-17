import sys
import numpy as np
from PIL import Image
from scipy import ndimage

root = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/'
work = root + 'reviews/work_r1/'
for f in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    im = Image.open(root + f + '.png').convert('RGBA')
    a = np.array(im)
    al = a[..., 3]
    opaque = al > 128
    ys, xs = np.nonzero(al > 10)
    lab, n = ndimage.label(al > 10)
    sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
    big = int(np.argmax(sizes)) + 1
    stray = [(int(s)) for i, s in enumerate(sizes) if i + 1 != big]
    partial = ((al > 10) & (al < 245)).sum()
    # bright / white fringe in partial alpha
    rgb = a[..., :3].astype(int)
    fringe = ((al > 10) & (al < 200) & (rgb.min(axis=2) > 180)).sum()
    print(f, 'bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'margins L%d T%d R%d B%d' % (
        xs.min(), ys.min(), 1535 - xs.max(), 1023 - ys.max()),
        'components', n, 'stray px', sum(stray), 'largest stray', max(stray) if stray else 0,
        'partial', int(partial), 'white fringe', int(fringe))
    # composite on grey and white for inspection
    for name, col in (('grey', (128, 128, 128, 255)), ('white', (255, 255, 255, 255))):
        bg = Image.new('RGBA', im.size, col)
        bg.alpha_composite(im)
        bg.convert('RGB').save(work + f + '_' + name + '.png')
    # alpha map with low alpha boosted
    m = np.where(al > 0, 255, 0).astype(np.uint8)
    Image.fromarray(m).save(work + f + '_alphamask.png')
