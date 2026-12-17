import sys
import numpy as np
from PIL import Image
from scipy import ndimage

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/'
WORK = HD + 'reviews/work_r1/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

for v in VIEWS:
    im = np.array(Image.open(HD + v + '.png').convert('RGBA'))
    a = im[..., 3]
    h, w = a.shape
    corners = [a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]]
    opaque = a > 127
    ys, xs = np.nonzero(a > 0)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max())
    ys2, xs2 = np.nonzero(opaque)
    bbox2 = (xs2.min(), ys2.min(), xs2.max(), ys2.max())
    semi = ((a > 0) & (a < 255)).sum()
    semi_mid = ((a > 20) & (a < 235)).sum()
    rgb_under0 = (im[..., :3][a == 0].max(axis=1) > 8).sum()
    lab, n = ndimage.label(a > 0)
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
    big = int(np.argmax(sizes)) + 1
    stray = (sizes < sizes.max() * 0.01)
    stray_px = int(sizes[stray].sum())
    # stray with alpha > 127
    lab2, n2 = ndimage.label(opaque)
    sizes2 = ndimage.sum(np.ones_like(a), lab2, range(1, n2 + 1))
    stray2 = sizes2[sizes2 < sizes2.max() * 0.01]
    print(v, 'size', (w, h), 'corners', corners, 'bbox>0', bbox, 'bbox>127', bbox2,
          'semi', int(semi), 'semi20-235', int(semi_mid), 'rgb>8 under a0', int(rgb_under0))
    print('   comps a>0', n, 'stray px', stray_px, '| comps a>127', n2, 'stray opaque comps', len(stray2),
          'px', int(stray2.sum()), 'largest stray', int(stray2.max()) if len(stray2) else 0)
    # alpha histogram
    hist = np.histogram(a, bins=[0, 1, 32, 64, 128, 192, 255, 256])[0]
    print('   alpha hist', hist.tolist())
    # visualization: alpha on checker / magenta
    bg = np.zeros((h, w, 3), np.float32)
    bg[...] = (255, 0, 255)
    af = a[..., None] / 255.0
    comp = im[..., :3] * af + bg * (1 - af)
    Image.fromarray(comp.astype(np.uint8)).save(WORK + v + '_on_magenta.png')
    Image.fromarray(((a > 0) & (a < 255)).astype(np.uint8) * 255).save(WORK + v + '_semi.png')
    # base overlay
    b = np.array(Image.open(BASE + v + '.png').convert('RGBA'))[..., 3] > 127
    ov = np.zeros((h, w, 3), np.uint8)
    ov[b & opaque] = (180, 180, 180)
    ov[b & ~opaque] = (255, 60, 60)   # base only (red)
    ov[~b & opaque] = (60, 200, 255)  # new only (blue)
    Image.fromarray(ov).save(WORK + v + '_overlay_base.png')
    iou = (b & opaque).sum() / (b | opaque).sum()
    # IoU above y of hem (upper body region): rows above 55% of bbox height
    print('   base iou', round(float(iou), 4), 'base-only px', int((b & ~opaque).sum()),
          'new-only px', int((~b & opaque).sum()))
