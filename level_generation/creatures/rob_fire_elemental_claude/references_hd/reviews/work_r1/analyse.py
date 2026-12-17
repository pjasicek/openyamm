"""Reviewer 1 alpha / outline analysis for the fire elemental masters."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd'
WORK = ROOT + '/reviews/work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}


def load(tier, view):
    return np.array(Image.open(f'{TIERS[tier]}/{view}.png').convert('RGBA'))


def stats(tier, view):
    im = load(tier, view)
    a = im[..., 3]
    h, w = a.shape
    solid = a >= 128
    lab, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, n + 1)) if n else []
    main = int(np.argmax(sizes)) + 1 if n else 0
    mainmask = lab == main
    ys, xs = np.nonzero(mainmask)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max())
    # semi-transparent pixels away from the main body (more than 6 px off it)
    dist = ndimage.distance_transform_edt(~mainmask)
    far = dist > 6
    stray_any = int(((a > 0) & far).sum())
    stray_8 = int(((a > 8) & far).sum())
    stray_32 = int(((a > 32) & far).sum())
    stray_max = int(a[far].max())
    other_solid = int(solid.sum() - mainmask.sum())
    # halo: semi-alpha band 1..6 px outside the solid body
    band = (dist > 0) & (dist <= 6)
    halo_mean = float(a[band].mean())
    semi = int(((a > 0) & (a < 255)).sum())
    rgb0 = im[..., :3][a == 0]
    rgb0_nonzero = int((rgb0.max(axis=1) > 0).sum()) if len(rgb0) else 0
    rgb0_white = int((rgb0.min(axis=1) > 200).sum()) if len(rgb0) else 0
    print(f'{tier} {view:17s} bbox x{bbox[0]}-{bbox[2]} y{bbox[1]}-{bbox[3]} '
          f'margins L{bbox[0]} R{w - 1 - bbox[2]} T{bbox[1]} B{h - 1 - bbox[3]} | solid comps {n} other_solid {other_solid} '
          f'| stray a>0 {stray_any} a>8 {stray_8} a>32 {stray_32} max {stray_max} | halo mean {halo_mean:.1f} '
          f'| semi {semi} | rgb under a0 nonzero {rgb0_nonzero} white {rgb0_white}')
    return mainmask, a


def iou(m1, m2):
    return (m1 & m2).sum() / max(1, (m1 | m2).sum())


def main():
    masks = {}
    for t in TIERS:
        for v in VIEWS:
            masks[(t, v)] = stats(t, v)
    for v in VIEWS:
        a = masks[('A', v)][0]
        for t in ('B', 'C'):
            b = masks[(t, v)][0]
            print(f'IoU A vs {t} {v}: {iou(a, b):.4f}  A-only {int((a & ~b).sum())}  {t}-only {int((b & ~a).sum())}')
            # overlay: A only red, tier only green, both grey
            ov = np.zeros(a.shape + (3,), np.uint8)
            ov[a & b] = (90, 90, 90)
            ov[a & ~b] = (255, 0, 0)
            ov[b & ~a] = (0, 255, 0)
            Image.fromarray(ov).save(f'{WORK}/ov_{t}_{v}.png')
    # stray visualisation: alpha boosted
    for t in TIERS:
        row = []
        for v in VIEWS:
            a = masks[(t, v)][1].astype(np.float32)
            vis = np.clip(a * 8, 0, 255).astype(np.uint8)
            row.append(vis)
        Image.fromarray(np.concatenate(row, axis=1)).resize((5 * 256, 384)).save(f'{WORK}/alpha_x8_{t}.png')


if __name__ == '__main__':
    sys.exit(main())
