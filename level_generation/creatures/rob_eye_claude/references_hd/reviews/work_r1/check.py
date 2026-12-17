import sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
A = ROOT + '/rob_eye_claude/references_hd'
C = A + '/tier_c'
BASE = ROOT + '/mm9_eye_claude/references_hd'
OUT = A + '/reviews/work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def load(p):
    im = Image.open(p)
    return im.mode, np.array(im.convert('RGBA'))


def iou(a, b):
    return (a & b).sum() / max(1, (a | b).sum())


for v in VIEWS:
    print('==', v)
    masks = {}
    for name, d in (('A', A), ('C', C), ('base', BASE)):
        mode, arr = load(f'{d}/{v}.png')
        al = arr[..., 3]
        h, w = al.shape
        m = al > 127
        masks[name] = m
        ys, xs = np.nonzero(al > 0)
        corners = [al[0, 0], al[0, -1], al[-1, 0], al[-1, -1]]
        semi = ((al > 0) & (al < 255)).sum()
        any_a = (al > 0)
        lab, n = ndimage.label(any_a)
        sizes = ndimage.sum(any_a, lab, range(1, n + 1)) if n else []
        big = int(np.argmax(sizes)) + 1 if n else 0
        stray = any_a & (lab != big)
        # rgb under alpha 0
        rgb0 = arr[..., :3][al == 0]
        nz_rgb0 = (rgb0.max(axis=1) > 8).sum()
        print(f' {name:4s} mode={mode} size={w}x{h} corners={corners} opaque={m.sum()} semi={semi} '
              f'bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} '
              f'comps={n} stray_px={stray.sum()} stray_maxA={al[stray].max() if stray.any() else 0} '
              f'rgb_under_a0={nz_rgb0}')
        mb = (al > 127)
        ys2, xs2 = np.nonzero(mb)
        print(f'      opaque bbox x{xs2.min()}-{xs2.max()} y{ys2.min()}-{ys2.max()}; '
              f'edge margin L{xs2.min()} R{w-1-xs2.max()} T{ys2.min()} B{h-1-ys2.max()}')
        if name != 'base':
            # visualise stray alpha
            vis = np.zeros((h, w, 3), np.uint8)
            vis[m] = (90, 90, 90)
            vis[(al > 0) & (al <= 127)] = (255, 0, 0)
            vis[stray & (al > 127)] = (255, 255, 0)
            Image.fromarray(vis).save(f'{OUT}/alpha_{name}_{v}.png')
    a, c, b = masks['A'], masks['C'], masks['base']
    h = a.shape[0]
    head = slice(0, int(h * 0.45))
    print(f' IoU A-C full={iou(a, c):.3f} A-C top45%={iou(a[head], c[head]):.3f} '
          f'A-C bottom={iou(a[int(h*0.45):], c[int(h*0.45):]):.3f} '
          f'A-base={iou(a, b):.3f} C-base={iou(c, b):.3f} '
          f'A-base top={iou(a[head], b[head]):.3f} C-base top={iou(c[head], b[head]):.3f}')
    ov = np.zeros(a.shape + (3,), np.uint8)
    ov[..., 0] = a * 255
    ov[..., 1] = c * 255
    ov[..., 2] = b * 160
    Image.fromarray(ov).save(f'{OUT}/overlay_A_red_C_green_base_blue_{v}.png')
