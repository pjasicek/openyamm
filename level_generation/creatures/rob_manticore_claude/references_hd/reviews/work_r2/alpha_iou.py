import sys
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude/references_hd'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m278_claude/references_hd'
OUT = ROOT + '/reviews/work_r2'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def load(p):
    im = Image.open(p)
    return im.mode, np.array(im.convert('RGBA'))


def stats(name, a):
    al = a[..., 3]
    h, w = al.shape
    op = al > 127
    semi = (al > 8) & (al < 248)
    ys, xs = np.nonzero(al > 8)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    edge = 0
    if len(xs):
        edge = int((al[0, :] > 8).sum() + (al[-1, :] > 8).sum() + (al[:, 0] > 8).sum() + (al[:, -1] > 8).sum())
    zero = al == 0
    rgb_under0 = int((a[..., :3][zero].max(axis=1) > 10).sum()) if zero.any() else 0
    # semi-transparent pixels not adjacent to the opaque body (detached haze)
    from scipy import ndimage
    near = ndimage.binary_dilation(op, iterations=6)
    detached = int((semi & ~near).sum())
    # small detached opaque islands
    lab, n = ndimage.label(al > 8)
    sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1)) if n else []
    small = int(sum(1 for s in sizes if s < 2000))
    print(f'{name}: {w}x{h} opaque={op.sum()} semi={semi.sum()} detachedSemi={detached} bbox={bbox} edgePx={edge} '
          f'rgbUnderA0={rgb_under0} islands={n} small<2000={small}')
    return op


def iou(a, b):
    return (a & b).sum() / max(1, (a | b).sum())


def main():
    tiers = {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}
    for v in VIEWS:
        mode, b = load(f'{BASE}/{v}.png')
        bop = b[..., 3] > 127
        print(f'base {v} mode={mode}')
        for t, d in tiers.items():
            mode, a = load(f'{d}/{v}.png')
            op = stats(f'  {t} {v} ({mode})', a)
            if op.shape == bop.shape:
                print(f'    IoU vs base = {iou(op, bop):.4f}  only_new={int((op & ~bop).sum())} only_base={int((bop & ~op).sum())}')
                # diff image
                d_im = np.zeros(op.shape + (3,), np.uint8)
                d_im[op & bop] = (128, 128, 128)
                d_im[op & ~bop] = (255, 0, 0)
                d_im[~op & bop] = (0, 160, 255)
                Image.fromarray(d_im).save(f'{OUT}/diff_{t}_{v}.png')
            # composite on mid grey
            rgb = a[..., :3].astype(float)
            al = a[..., 3:4].astype(float) / 255
            comp = rgb * al + np.array([200, 200, 200]) * (1 - al)
            Image.fromarray(comp.astype(np.uint8)).save(f'{OUT}/grey_{t}_{v}.png')
    for v in ['00_three_quarter', '01_front', '02_back']:
        mode, a = load(f'{ROOT}/prop_wings/{v}.png')
        stats(f'wings {v} ({mode})', a)
        rgb = a[..., :3].astype(float)
        al = a[..., 3:4].astype(float) / 255
        comp = rgb * al + np.array([200, 200, 200]) * (1 - al)
        Image.fromarray(comp.astype(np.uint8)).save(f'{OUT}/grey_wings_{v}.png')


main()
