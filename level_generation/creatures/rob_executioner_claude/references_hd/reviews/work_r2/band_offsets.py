"""Per-band outward / inward distance of the executioner outline from the devil outline (px), skin-only approximation
by row bands; also width per row at chosen landmarks."""
import numpy as np
from PIL import Image
from scipy import ndimage

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
D = C + 'rob_devil_claude/references_hd/'
E = C + 'rob_executioner_claude/references_hd/'
for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(D + v + '.png').convert('RGBA'))[..., 3] > 128
    b = np.array(Image.open(E + v + '.png').convert('RGBA'))[..., 3] > 128
    ys = np.nonzero(a.any(1))[0]
    top, bot = ys.min(), ys.max()
    h = bot - top
    da = ndimage.distance_transform_edt(~a)
    db = ndimage.distance_transform_edt(~b)
    out = []
    for f0 in np.arange(0, 1.0, 0.1):
        r0, r1 = int(top + f0 * h), int(top + (f0 + 0.1) * h)
        o = da[r0:r1][b[r0:r1]]
        i = db[r0:r1][a[r0:r1]]
        out.append(f'{f0:.1f}:+{np.percentile(o, 99):.0f}/-{np.percentile(i, 99):.0f}')
    print(v, 'IoU', round(float((a & b).sum() / (a | b).sum()), 3), ' '.join(out))
