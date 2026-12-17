import sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
NEW = ROOT + 'rob_blooddrinker_claude/references_hd/'
BASE = ROOT + 'mm8_m468_claude/references_hd/'
WORK = NEW + 'reviews/work_r1/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def stats(path):
    im = np.array(Image.open(path).convert('RGBA'))
    a = im[..., 3]
    h, w = a.shape
    corners = [a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]]
    opaque = a > 127
    semi = (a > 0) & (a < 255)
    lowsemi = (a > 0) & (a <= 127)
    lab, n = ndimage.label(a > 16)
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1)) if n else []
    big = int(np.argmax(sizes)) + 1 if n else 0
    stray = int(sum(s for i, s in enumerate(sizes) if i + 1 != big))
    ys, xs = np.nonzero(opaque)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max())
    margins = (bbox[0], bbox[1], w - 1 - bbox[2], h - 1 - bbox[3])
    edge = int(opaque[0].sum() + opaque[-1].sum() + opaque[:, 0].sum() + opaque[:, -1].sum())
    # RGB under alpha 0
    rgb0 = im[..., :3][a == 0]
    rgb0_nonzero = int((rgb0.max(axis=1) > 8).sum()) if rgb0.size else 0
    # light fringe: semi pixels that are very bright
    fr = im[semi]
    white_fringe = int(((fr[:, :3].min(axis=1) > 200)).sum()) if fr.size else 0
    print(f'{path.split("creatures/")[1]} {w}x{h} corners={corners} opaque={int(opaque.sum())} '
          f'semi={int(semi.sum())} lowsemi={int(lowsemi.sum())} comps={n} stray_px={stray} bbox={bbox} '
          f'margins(l,t,r,b)={margins} edge_opaque={edge} rgb_under_a0={rgb0_nonzero} white_fringe={white_fringe}')
    return opaque


def iou(a, b):
    return (a & b).sum() / max(1, (a | b).sum())


for v in VIEWS:
    n = stats(NEW + v + '.png')
    b = stats(BASE + v + '.png')
    print(f'  IoU vs base (raw, no fit) {v}: {iou(n, b):.4f}  new-only={int((n & ~b).sum())} base-only={int((b & ~n).sum())}')
    ov = np.zeros(n.shape + (3,), np.uint8)
    ov[n & b] = (128, 128, 128)
    ov[n & ~b] = (255, 0, 0)
    ov[b & ~n] = (0, 160, 255)
    Image.fromarray(ov).save(WORK + f'overlay_{v}.png')

for v in ['00_three_quarter', '01_front', '02_back']:
    stats(NEW + 'prop_wings/' + v + '.png')
