"""Reviewer 1: alpha IoU and outline diff of each tier's clean head master against the base mm6_gua head views."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
BASE = ROOT / 'mm6_gua_rebuild_claude/references_head'
HEAD = ROOT / 'rob_soldier_claude/references_hd/head'
WORK = HEAD / 'reviews/work_r1'
PAIRS = [('01_front.png', '00_front.png'), ('02_back.png', '03_back.png'), ('03_left.png', '02_left.png'),
         ('04_right.png', '04_right.png')]
TIERS = [('A', HEAD / 'clean'), ('B', HEAD / 'tier_b/clean'), ('C', HEAD / 'tier_c/clean')]


def load(path):
    im = Image.open(path)
    return im.mode, im.size, np.asarray(im.convert('RGBA'))


def bbox(mask):
    ys, xs = np.nonzero(mask)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None


for tier, folder in TIERS:
    for name, basename in PAIRS:
        mode, size, img = load(folder / name)
        _, bsize, base = load(BASE / basename)
        a = img[..., 3]
        b = base[..., 3]
        ma = a > 127
        mb = b > 127
        inter = (ma & mb).sum()
        union = (ma | mb).sum()
        semi = ((a > 8) & (a < 247)).sum()
        corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
        # fringe: visible pixels whose colour is near white (halo)
        vis = a > 8
        rgb = img[..., :3].astype(int)
        white = vis & (rgb.min(axis=2) > 235) & (a < 200)
        edge_touch = bool(ma[0, :].any() or ma[-1, :].any() or ma[:, 0].any() or ma[:, -1].any())
        print(f'{tier} {name}: mode={mode} size={size} base={bsize} IoU={inter / union:.4f} '
              f'only_new={int((ma & ~mb).sum())} only_base={int((mb & ~ma).sum())} semi={int(semi)} '
              f'corners={corners} whitefringe={int(white.sum())} edge_touch={edge_touch} '
              f'bbox={bbox(ma)} base_bbox={bbox(mb)}')
        # diff image: red = new only, blue = base only, grey = both
        diff = np.zeros((*ma.shape, 3), np.uint8)
        diff[ma & mb] = (128, 128, 128)
        diff[ma & ~mb] = (255, 0, 0)
        diff[mb & ~ma] = (0, 80, 255)
        Image.fromarray(diff).resize((627, 627)).save(WORK / f'diff_{tier}_{name}')
