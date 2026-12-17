import numpy as np
from PIL import Image
from scipy import ndimage

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
H = R + 'head/'


def contrast(p, box, sig):
    a = np.asarray(Image.open(p).convert('RGBA')).astype(float)
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1]
    L = sub[..., :3].mean(axis=2)
    band = ndimage.gaussian_filter(L, sig * 0.5) - ndimage.gaussian_filter(L, sig * 4)
    m = ndimage.binary_erosion(sub[..., 3] > 200, iterations=int(sig * 4))
    return band[m].std() / L[m].mean()


# head hood upper side region (head scale ~4x the body's hood)
print('head C 03 upper', round(contrast(H + 'tier_c/03_left.png', (450, 250, 900, 600), 8), 4))
print('head C 02 upper', round(contrast(H + 'tier_c/02_back.png', (450, 250, 800, 600), 8), 4))
print('head A 03 upper', round(contrast(H + '03_left.png', (450, 250, 900, 600), 8), 4))
# body hood regions (find via the earlier crop geometry: top of figure + 20..110)
for tag, d in (('A', R), ('C', R + 'tier_c/')):
    for v in ('02_back', '03_left'):
        a = np.asarray(Image.open(d + v + '.png').convert('RGBA'))
        ys, xs = np.where(a[..., 3] > 128)
        top = ys.min()
        cx = int(xs[ys < top + 100].mean())
        box = (cx - 45, top + 20, cx + 45, top + 110)
        print('body', tag, v, round(contrast(d + v + '.png', box, 2), 4))
