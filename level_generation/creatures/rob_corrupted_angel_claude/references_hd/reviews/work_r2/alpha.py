import sys
import numpy as np
from PIL import Image
from scipy import ndimage

P = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/'
B = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/v2/'
W = P + 'reviews/work_r2/'
HB = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m150_v2/'

views = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
sets = [(P, v, B) for v in views] + [(P + 'head/', v, HB) for v in views[1:]]
for d, v, bd in sets:
    im = Image.open(d + v + '.png')
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    rgb = a[..., :3].astype(int).sum(-1)
    hist = [(al == 0).mean(), ((al > 0) & (al < 128)).mean(), ((al >= 128) & (al < 255)).mean(), (al == 255).mean()]
    rgb_under0 = ((al == 0) & (rgb > 0)).sum()
    m = al >= 128
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1)) if n else []
    big = sorted(sizes, reverse=True)[:3]
    small = sum(1 for s in sizes if s < 200)
    smallpx = sum(s for s in sizes if s < 200)
    # faint specks: alpha 1..127 components away from main body
    faint = (al > 0) & (al < 128)
    labf, nf = ndimage.label(faint)
    # edge: border rows/cols opaque?
    border = max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max())
    bb = np.argwhere(m)
    y0, x0 = bb.min(0)
    y1, x1 = bb.max(0)
    bm = np.array(Image.open(bd + v + '.png').convert('RGBA'))[..., 3] >= 128
    iou = (m & bm).sum() / max(1, (m | bm).sum()) if bm.shape == m.shape else -1
    # light halo: opaque-ish edge pixels that are near white
    edge = m & ~ndimage.binary_erosion(m, iterations=2)
    lum = a[..., :3].astype(int).mean(-1)
    white_edge = ((lum > 225) & edge).sum() / max(1, edge.sum())
    print(f'{d[-5:]}{v}: size {im.size} mode {im.mode} a0 {hist[0]:.3f} a<128 {hist[1]:.4f} a128-254 {hist[2]:.4f} '
          f'a255 {hist[3]:.3f} rgb_under_a0 {rgb_under0} comps {n} big {[int(s) for s in big]} '
          f'small<200 {small} ({int(smallpx)} px) faintcomps {nf} border {border} bbox x{x0}-{x1} y{y0}-{y1} '
          f'iou_vs_base {iou:.4f} white_edge {white_edge:.3f}')
    # speck map: show alpha > 0 as white on black, components < 200 highlighted red
    vis = np.zeros(al.shape + (3,), np.uint8)
    vis[al > 0] = (80, 80, 80)
    vis[m] = (200, 200, 200)
    if n:
        smallmask = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s < 200])
        vis[ndimage.binary_dilation(smallmask, iterations=3)] = (255, 0, 0)
    vis[faint & ~m] = (0, 160, 255)
    tag = ('head_' if 'head' in d else '') + v
    Image.fromarray(vis).save(W + 'alpha_' + tag + '.png')
