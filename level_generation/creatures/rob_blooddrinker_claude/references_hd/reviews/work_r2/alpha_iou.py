import numpy as np
from PIL import Image

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude/references_hd/'
B = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_claude/references_hd/'
W = R + 'reviews/work_r2/'
views = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def stats(path):
    a = np.asarray(Image.open(path).convert('RGBA'))
    al = a[..., 3]
    h, w = al.shape
    corners = [al[0, 0], al[0, -1], al[-1, 0], al[-1, -1]]
    semi = ((al > 0) & (al < 255)).sum()
    nz = al > 8
    ys, xs = np.nonzero(nz)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    edge = (nz[0].sum(), nz[-1].sum(), nz[:, 0].sum(), nz[:, -1].sum())
    # components of the alpha>8 mask
    try:
        from scipy import ndimage
        lab, n = ndimage.label(nz)
        sizes = np.bincount(lab.ravel())[1:]
        big = sorted(sizes)[::-1][:5]
        small = int((sizes < 2000).sum())
        smallpx = int(sizes[sizes < 2000].sum())
    except Exception:
        n, big, small, smallpx = -1, [], -1, -1
    return a, dict(size=(w, h), corners=[int(c) for c in corners], semi=int(semi), opaque=int((al == 255).sum()),
                   bbox=bbox, edge=edge, ncomp=n, big=[int(x) for x in big], small=small, smallpx=smallpx)


for v in views:
    a, s = stats(R + v + '.png')
    b, sb = stats(B + v + '.png')
    ma = a[..., 3] > 127
    mb = b[..., 3] > 127
    iou = (ma & mb).sum() / max(1, (ma | mb).sum())
    print(v, 'new', s)
    print(v, 'base', sb)
    print(v, 'IoU(raw, a>127) =', round(float(iou), 4), 'onlynew', int((ma & ~mb).sum()), 'onlybase', int((mb & ~ma).sum()))
    # diff image: red = only new, blue = only base, white = both
    d = np.zeros(ma.shape + (3,), np.uint8)
    d[ma & mb] = (200, 200, 200)
    d[ma & ~mb] = (255, 0, 0)
    d[mb & ~ma] = (0, 120, 255)
    Image.fromarray(d).resize((512, 768)).save(W + f'diff_{v}.png')
    # alpha visualisation on magenta
    al = a[..., 3]
    vis = np.zeros(al.shape + (3,), np.uint8)
    vis[...] = (255, 0, 255)
    f = al[..., None] / 255.0
    vis = (a[..., :3] * f + vis * (1 - f)).astype(np.uint8)
    Image.fromarray(vis).save(W + f'magenta_{v}.png')

for v in ['00_three_quarter', '01_front', '02_back']:
    a, s = stats(R + 'prop_wings/' + v + '.png')
    print('prop', v, s)
    al = a[..., 3]
    vis = np.zeros(al.shape + (3,), np.uint8)
    vis[...] = (255, 0, 255)
    f = al[..., None] / 255.0
    vis = (a[..., :3] * f + vis * (1 - f)).astype(np.uint8)
    Image.fromarray(vis).save(W + f'magenta_prop_{v}.png')
