"""IoU of succubus vs witch masters below a row cut, plus horn band stats and max outline offset per band."""
import numpy as np
from PIL import Image
from scipy import ndimage

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
W = C + 'rob_witch_claude/references_hd/'
S = C + 'rob_succubus_claude/references_hd/'
for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    a = np.array(Image.open(W + v + '.png').convert('RGBA'))[..., 3] > 128
    b = np.array(Image.open(S + v + '.png').convert('RGBA'))[..., 3] > 128
    ys = np.nonzero(a.any(1))[0]
    top, bot = ys.min(), ys.max()
    h = bot - top
    res = []
    for frac in (0.15, 0.25):
        cut = int(top + frac * h)
        aa, bb = a[cut:], b[cut:]
        res.append(f'iou>{frac}={(aa & bb).sum() / (aa | bb).sum():.4f}')
    # distance of new-only pixels from base outline, per band
    da = ndimage.distance_transform_edt(~a)
    db = ndimage.distance_transform_edt(~b)
    bands = {'top0-15': (0, 0.15), 'shoulder15-35': (0.15, 0.35), 'mid35-65': (0.35, 0.65), 'low65-100': (0.65, 1.01)}
    bs = []
    for name, (f0, f1) in bands.items():
        r0, r1 = int(top + f0 * h), int(top + f1 * h)
        out = da[r0:r1][b[r0:r1]]
        inn = db[r0:r1][a[r0:r1]]
        bs.append(f'{name}: out_p99={np.percentile(out, 99.5):.0f} max={out.max():.0f} in_max={inn.max():.0f}')
    bys = np.nonzero(b.any(1))[0]
    print(v, f'base top={top} new top={bys.min()} (horn rise {top - bys.min()} px), head h~{h/8:.0f}', *res)
    print('   ', ' | '.join(bs))
