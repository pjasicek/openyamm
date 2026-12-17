import sys
import numpy as np
from PIL import Image
from scipy import ndimage

root = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd/'
work = root + 'reviews/work_r1/'
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for n in names:
    im = Image.open(root + n + '.png')
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    print(n, im.size, im.mode)
    print('  alpha 0:', (al == 0).mean().round(3), ' 255:', (al == 255).mean().round(3),
          ' semi:', ((al > 0) & (al < 255)).mean().round(4))
    solid = al > 128
    ys, xs = np.nonzero(solid)
    print('  bbox solid x', xs.min(), xs.max(), 'y', ys.min(), ys.max(), 'w', xs.max() - xs.min(), 'h', ys.max() - ys.min())
    lab, nl = ndimage.label(al > 0)
    sizes = ndimage.sum(np.ones_like(al), lab, range(1, nl + 1))
    order = np.argsort(-sizes)
    print('  components alpha>0:', nl, 'largest', sizes[order[:5]].astype(int))
    stray = (lab > 0) & (lab != order[0] + 1)
    print('  stray px (not main comp):', int(stray.sum()), 'max alpha in stray', int(al[stray].max()) if stray.any() else 0)
    lab2, nl2 = ndimage.label(al > 128)
    s2 = ndimage.sum(np.ones_like(al), lab2, range(1, nl2 + 1))
    print('  components alpha>128:', nl2, 'sizes', np.sort(s2)[::-1][:5].astype(int))
    # RGB under alpha 0
    z = al == 0
    print('  max RGB under alpha0:', int(a[..., :3][z].max()) if z.any() else -1)
    # bottom profile: lowest solid y per column, find paw bottoms
    cols = np.where(solid.any(axis=0))[0]
    low = np.array([np.nonzero(solid[:, c])[0].max() for c in cols])
    # group columns whose low point is near global bottom
    bottom = low.max()
    near = cols[low > bottom - 40]
    groups = np.split(near, np.where(np.diff(near) > 5)[0] + 1)
    print('  global bottom', bottom)
    for g in groups:
        sub = low[np.isin(cols, g)]
        print('   paw cols', g.min(), g.max(), 'lowest', sub.max())
    # width per row band
    for frac in [0.1, 0.25, 0.4, 0.55, 0.7, 0.85]:
        y = int(ys.min() + frac * (ys.max() - ys.min()))
        row = np.nonzero(solid[y])[0]
        print('   row %.2f y %d width %d (%d..%d)' % (frac, y, row.max() - row.min(), row.min(), row.max()))
    # composite on grey for viewing
    rgb = a[..., :3].astype(float)
    f = al[..., None] / 255.0
    comp = rgb * f + 128 * (1 - f)
    Image.fromarray(comp.astype(np.uint8)).save(work + n + '_grey.png')
    # alpha visualisation boosted
    vis = np.clip(al.astype(int) * 20, 0, 255).astype(np.uint8)
    Image.fromarray(vis).save(work + n + '_alpha_boost.png')
