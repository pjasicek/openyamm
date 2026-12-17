import sys
import numpy as np
from PIL import Image
from scipy import ndimage

NEW = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hound_claude/references_hd/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/reviews/work_r2/'
VIEWS = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']


def stats(path):
    im = Image.open(path)
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    h, w = al.shape
    solid = al > 127
    lab, n = ndimage.label(al > 16)
    sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1)) if n else []
    sizes = sorted([int(s) for s in sizes], reverse=True)
    ys, xs = np.nonzero(al > 16)
    border = (al[0, :].max(), al[-1, :].max(), al[:, 0].max(), al[:, -1].max())
    semi = ((al > 16) & (al < 240)).sum()
    # bright halo: semi-transparent pixels with high rgb
    rgb = a[..., :3].astype(int)
    edge = (al > 16) & (al < 200)
    halo = edge & (rgb.mean(axis=2) > 170)
    return dict(mode=im.mode, size=(w, h), n_comp=n, comp_sizes=sizes[:8],
                bbox=(int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())),
                border_alpha=tuple(int(b) for b in border), semi=int(semi), solid=int(solid.sum()),
                halo_px=int(halo.sum()), al_min_nonzero=int(al[al > 0].min()) if (al > 0).any() else 0,
                hist=np.histogram(al, bins=[0, 1, 17, 128, 240, 255, 256])[0].tolist()), solid


for v in VIEWS:
    sn, mn = stats(NEW + v)
    sb, mb = stats(BASE + v)
    iou = (mn & mb).sum() / max(1, (mn | mb).sum())
    print(v)
    print('  new ', sn)
    print('  base', sb)
    print('  raw IoU(no fit)', round(float(iou), 4))
    # overlay image: red = base only, green = new only, gray = both
    ov = np.zeros(mn.shape + (3,), np.uint8)
    ov[mn & mb] = (120, 120, 120)
    ov[mb & ~mn] = (255, 0, 0)
    ov[mn & ~mb] = (0, 255, 0)
    Image.fromarray(ov).save(OUT + 'ov_' + v)
    # composite on white to see halos/specks
    a = np.array(Image.open(NEW + v).convert('RGBA')).astype(float)
    al = a[..., 3:4] / 255.0
    white = a[..., :3] * al + 255 * (1 - al)
    Image.fromarray(white.astype(np.uint8)).save(OUT + 'white_' + v)
    mag = a[..., :3] * al + np.array([255, 0, 255]) * (1 - al)
    Image.fromarray(mag.astype(np.uint8)).save(OUT + 'mag_' + v)
