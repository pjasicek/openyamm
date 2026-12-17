import sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}

masks = {}
for tier, d in TIERS.items():
    for v in VIEWS:
        im = Image.open(f'{d}/{v}.png')
        a = np.array(im.convert('RGBA')).astype(np.int32)
        al = a[..., 3]
        rgb = a[..., :3]
        h, w = al.shape
        hist = {
            'a0': int((al == 0).sum()),
            'a255': int((al == 255).sum()),
            'mid': int(((al > 0) & (al < 255)).sum()),
        }
        rgb_under0 = rgb[al == 0]
        mean_under0 = rgb_under0.mean(axis=0).round(1).tolist() if len(rgb_under0) else None
        solid = al >= 128
        lab, n = ndimage.label(solid)
        sizes = ndimage.sum(solid, lab, range(1, n + 1)) if n else []
        sizes = sorted([int(s) for s in sizes], reverse=True)
        weak = (al > 0) & (al < 128)
        lab2, n2 = ndimage.label(al > 0)
        sizes2 = sorted([int(s) for s in ndimage.sum(al > 0, lab2, range(1, n2 + 1))], reverse=True) if n2 else []
        ys, xs = np.nonzero(solid)
        bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
        margins = (bbox[0], bbox[1], w - 1 - bbox[2], h - 1 - bbox[3])
        # border alpha
        border = np.concatenate([al[0], al[-1], al[:, 0], al[:, -1]])
        # light halo: bright pixels at edge (alpha mid) with high luminance
        lum = rgb.mean(axis=2)
        edge = ndimage.binary_dilation(~solid, iterations=2) & solid
        halo = float((lum[edge] > 200).mean()) if edge.any() else 0
        print(f'{tier} {v}: size {w}x{h} mode {im.mode} {hist} rgb_under_a0 {mean_under0}')
        print(f'   solid comps {n} largest {sizes[:4]}; any-alpha comps {n2} top {sizes2[:4]}; weak px {int(weak.sum())}')
        print(f'   bbox {bbox} margins L,T,R,B {margins}; border max alpha {int(border.max())}; edge bright frac {halo:.3f}')
        masks[(tier, v)] = solid

# outline IoU of B and C vs A
for tier in ['B', 'C']:
    for v in VIEWS:
        m0 = masks[('A', v)]
        m1 = masks[(tier, v)]
        iou = (m0 & m1).sum() / (m0 | m1).sum()
        xor = m0 ^ m1
        # biggest xor blob
        lab, n = ndimage.label(xor)
        top = sorted([int(s) for s in ndimage.sum(xor, lab, range(1, n + 1))], reverse=True)[:3] if n else []
        print(f'IoU {tier} vs A {v}: {iou:.4f}; A-only {int((m0 & ~m1).sum())}, {tier}-only {int((m1 & ~m0).sum())}; '
              f'largest xor blobs {top}')
        diff = np.zeros(m0.shape + (3,), np.uint8)
        diff[m0 & m1] = (90, 90, 90)
        diff[m0 & ~m1] = (255, 0, 0)
        diff[m1 & ~m0] = (0, 255, 0)
        Image.fromarray(diff).save(f'{ROOT}/reviews/work_r2/overlay_{tier}_{v}.png')
