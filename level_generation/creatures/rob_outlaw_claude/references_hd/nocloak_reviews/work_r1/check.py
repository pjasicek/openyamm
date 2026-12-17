import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
WORK = ROOT / 'nocloak_reviews' / 'work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def load(p):
    im = Image.open(p)
    return im.mode, im.size, np.array(im.convert('RGBA'))


for view in VIEWS:
    bmode, bsize, base = load(ROOT / 'nocloak_base' / f'{view}.png')
    ba = base[..., 3]
    print(f'== {view} base mode={bmode} size={bsize} alpha uniq={len(np.unique(ba))}')
    for tier in ['nocloak_a', 'nocloak_b']:
        mode, size, img = load(ROOT / tier / f'{view}.png')
        a = img[..., 3]
        bm = ba > 127
        m = a > 127
        inter = (bm & m).sum()
        union = (bm | m).sum()
        out = (m & ~bm).sum()
        miss = (bm & ~m).sum()
        partial = ((a > 0) & (a < 255)).sum()
        # background colour leaking: fully transparent pixel RGB not used, but check semi-alpha halo brightness
        edge = (a > 0) & (a < 200)
        halo = img[edge][:, :3].mean(axis=0) if edge.any() else None
        # alpha exact equal to base?
        same = (a == ba).mean()
        # border touching
        ys, xs = np.nonzero(m)
        bbox = (xs.min(), ys.min(), xs.max(), ys.max())
        print(f'  {tier}: mode={mode} size={size} IoU={inter / union:.4f} out={out} miss={miss} '
              f'partial={partial} alpha_equal={same:.4f} bbox={bbox} halo_rgb={halo}')
        # near-white/near-black pixels inside mask
        rgb = img[..., :3].astype(int)
        white = (m & (rgb.min(axis=2) > 235)).sum()
        black = (m & (rgb.max(axis=2) < 12)).sum()
        print(f'     white_in_mask={white} black_in_mask={black}')
