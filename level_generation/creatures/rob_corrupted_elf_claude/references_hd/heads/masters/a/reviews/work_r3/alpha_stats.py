import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
HEAD = ROOT / 'masters/a/head'
BASE = ROOT / 'masters/a/base'
OUT = ROOT / 'masters/a/reviews/work_r3'

VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def bbox(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


for v in VIEWS:
    im = np.array(Image.open(HEAD / f'{v}.png'))
    base = np.array(Image.open(BASE / f'{v}.png'))
    a = im[..., 3].astype(int)
    ba = base[..., 3].astype(int)
    h, w = a.shape
    print(f'== {v}: size {w}x{h} mode {Image.open(HEAD / f"{v}.png").mode}')
    print('  alpha hist: 0:', (a == 0).sum(), ' 1-15:', ((a >= 1) & (a <= 15)).sum(),
          ' 16-254:', ((a >= 16) & (a <= 254)).sum(), ' 255:', (a == 255).sum())
    rgb0 = im[..., :3][a == 0]
    print('  RGB nonzero under alpha 0:', int((rgb0.sum(axis=1) > 0).sum()))
    print('  bbox master', bbox(a > 0), ' base', bbox(ba > 0))
    edge = np.concatenate([a[0, :], a[-1, :], a[:, 0], a[:, -1]])
    print('  edge pixels alpha>0:', int((edge > 0).sum()))
    # white halo: semi-transparent pixels with bright RGB
    semi = (a > 0) & (a < 200)
    rgb = im[..., :3].astype(int)
    bright = semi & (rgb.min(axis=2) > 200)
    print('  semi px:', int(semi.sum()), ' bright semi px:', int(bright.sum()))
    # outside base: master only, base only
    m_only = (a > 127) & (ba <= 127)
    b_only = (ba > 127) & (a <= 127)
    print('  master-only px:', int(m_only.sum()), ' base-only px:', int(b_only.sum()))
    # holes: interior alpha 0 pockets
    from scipy import ndimage
    filled = ndimage.binary_fill_holes(a > 127)
    holes = filled & ~(a > 127)
    lab, n = ndimage.label(holes)
    sizes = ndimage.sum(holes, lab, range(1, n + 1)) if n else []
    print('  interior holes:', n, ' sizes>20:', [int(s) for s in sizes if s > 20])
    lab2, n2 = ndimage.label(a > 0)
    s2 = ndimage.sum(a > 0, lab2, range(1, n2 + 1)) if n2 else []
    print('  components:', n2, ' sizes:', sorted([int(s) for s in s2], reverse=True)[:6])
