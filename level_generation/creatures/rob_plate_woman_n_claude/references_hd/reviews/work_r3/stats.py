import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
WORK = ROOT / 'reviews' / 'work_r3'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': ROOT, 'B': ROOT / 'tier_b', 'C': ROOT / 'tier_c'}
HEADS = {'A': ROOT / 'head', 'B': ROOT / 'tier_b' / 'head', 'C': ROOT / 'tier_c' / 'head'}


def stats(path):
    im = Image.open(path)
    mode = im.mode
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    ys, xs = np.nonzero(al > 16)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    partial = np.count_nonzero((al > 0) & (al < 255))
    zero = np.count_nonzero(al == 0)
    # light halo: semi-transparent pixels that are bright
    semi = (al > 0) & (al < 200)
    bright_semi = np.count_nonzero(semi & (a[..., :3].mean(axis=2) > 200))
    # bg rgb under alpha 0
    bg = a[al == 0][:, :3]
    bgmax = int(bg.max()) if len(bg) else -1
    w, h = im.size
    margins = None
    if bbox:
        margins = (bbox[0], bbox[1], w - 1 - bbox[2], h - 1 - bbox[3])
    return f'{path.relative_to(ROOT)} {w}x{h} {mode} bbox={bbox} margins(l,t,r,b)={margins} ' \
           f'partial={partial} zero={zero} brightsemi={bright_semi} bgRGBmax={bgmax}'


for t, d in TIERS.items():
    for v in VIEWS:
        print(t, stats(d / f'{v}.png'))
for t, d in HEADS.items():
    for v in VIEWS[1:]:
        p = d / f'{v}.png'
        if p.exists():
            print('head', t, stats(p))

# overlay of tier silhouettes per view: A red, B green, C blue
for v in VIEWS:
    chans = []
    for t in 'ABC':
        al = np.array(Image.open(TIERS[t] / f'{v}.png').convert('RGBA'))[..., 3] > 128
        chans.append(al.astype(np.uint8) * 255)
    rgb = np.stack(chans, axis=2)
    Image.fromarray(rgb).save(WORK / f'overlay_{v}.png')
    a, b, c = [x > 0 for x in chans]
    def iou(x, y):
        return np.count_nonzero(x & y) / max(1, np.count_nonzero(x | y))
    print(v, 'IoU A-B %.3f A-C %.3f' % (iou(a, b), iou(a, c)))
