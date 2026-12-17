import sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
A = ROOT + 'rob_eye_claude/references_hd/'
C = A + 'tier_c/'
BASE = ROOT + 'mm9_eye_claude/references_hd/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
WORK = A + 'reviews/work_r2/'


def load(p):
    im = Image.open(p)
    return im.mode, im.size, np.array(im.convert('RGBA'))


def iou(m1, m2):
    return (m1 & m2).sum() / max((m1 | m2).sum(), 1)


def head_iou(m1, m2, frac=0.42):
    rows = np.where(m1.any(1) | m2.any(1))[0]
    top, bot = rows.min(), rows.max()
    cut = int(top + frac * (bot - top))
    return iou(m1[:cut], m2[:cut])


for v in VIEWS:
    out = []
    masks = {}
    for tag, d in (('A', A), ('C', C), ('base', BASE)):
        mode, size, a = load(d + v + '.png')
        al = a[..., 3]
        solid = al > 127
        masks[tag] = solid
        lab, n = ndimage.label(solid)
        sizes = ndimage.sum(solid, lab, range(1, n + 1)) if n else []
        main = int(max(sizes)) if n else 0
        stray = int(solid.sum() - main)
        partial = int(((al > 0) & (al < 255)).sum())
        faint = int(((al > 0) & (al <= 127)).sum())
        ys, xs = np.where(solid)
        bbox = (xs.min(), ys.min(), xs.max(), ys.max())
        edge = (bbox[0], bbox[1], size[0] - 1 - bbox[2], size[1] - 1 - bbox[3])
        rgb0 = a[al == 0][:, :3]
        rgb_under0 = float(rgb0.mean()) if len(rgb0) else 0.0
        out.append(f'  {tag}: mode {mode} size {size} solid {int(solid.sum())} comps {n} stray_solid {stray} '
                   f'partial {partial} faint(1-127) {faint} margins L,T,R,B {edge} meanRGB@a0 {rgb_under0:.1f} '
                   f'corner_alpha {al[0,0]},{al[-1,-1]}')
        if tag != 'base':
            vis = np.zeros((size[1], size[0], 3), np.uint8)
            vis[al > 0] = (255, 0, 255)
            vis[solid] = (255, 255, 255)
            Image.fromarray(vis).save(WORK + f'alpha_{tag}_{v}.png')
    print(v)
    print('\n'.join(out))
    print(f'  IoU A-C {iou(masks["A"], masks["C"]):.3f}  A-base {iou(masks["A"], masks["base"]):.3f}  '
          f'C-base {iou(masks["C"], masks["base"]):.3f}  lower(rows>0.42) A-C '
          f'{iou(masks["A"][700:], masks["C"][700:]):.3f}')
    ov = np.zeros(masks['A'].shape + (3,), np.uint8)
    ov[..., 0] = masks['A'] * 255
    ov[..., 1] = masks['C'] * 255
    ov[..., 2] = masks['base'] * 255
    Image.fromarray(ov).save(WORK + f'overlay_A_r_C_g_base_b_{v}.png')
