"""Reviewer 1: per-row and per-column outline offsets (px) between each tier master and the base head view."""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
BASE = ROOT / 'mm6_gua_rebuild_claude/references_head'
HEAD = ROOT / 'rob_soldier_claude/references_hd/head'
PAIRS = [('01_front.png', '00_front.png'), ('02_back.png', '03_back.png'), ('03_left.png', '02_left.png'),
         ('04_right.png', '04_right.png')]
TIERS = [('A', HEAD / 'clean'), ('B', HEAD / 'tier_b/clean'), ('C', HEAD / 'tier_c/clean')]


def mask(path):
    return np.asarray(Image.open(path).convert('RGBA'))[..., 3] > 127


def extents(m, axis):
    lo = np.full(m.shape[1 - axis], -1)
    hi = np.full(m.shape[1 - axis], -1)
    mm = m if axis == 1 else m.T
    for i, row in enumerate(mm):
        idx = np.nonzero(row)[0]
        if len(idx):
            lo[i], hi[i] = idx[0], idx[-1]
    return lo, hi


for tier, folder in TIERS:
    for name, bname in PAIRS:
        a = mask(folder / name)
        a[:150, :250] = False  # ignore stray corner specks
        b = mask(BASE / bname)
        out = []
        for axis, label in ((1, 'rows'), (0, 'cols')):
            la, ha = extents(a, axis)
            lb, hb = extents(b, axis)
            both = (la >= 0) & (lb >= 0)
            dl = np.where(both, la - lb, 0)
            dh = np.where(both, ha - hb, 0)
            il = int(np.argmax(np.abs(dl)))
            ih = int(np.argmax(np.abs(dh)))
            out.append(f'{label}: lo max {dl[il]:+d}@{il} p95 {np.percentile(np.abs(dl[both]), 95):.0f}, '
                       f'hi max {dh[ih]:+d}@{ih} p95 {np.percentile(np.abs(dh[both]), 95):.0f}')
        print(tier, name, ' | '.join(out))
