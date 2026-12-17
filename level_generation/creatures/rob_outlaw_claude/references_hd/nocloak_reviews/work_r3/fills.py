"""Reviewer 3: where the conform filled pixels (nearest/texture) and the Codex-region placeholder, per tier and view."""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
OUT = ROOT / 'nocloak_reviews' / 'work_r3'
for t in ['nocloak_a', 'nocloak_b']:
    for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
        f = np.asarray(Image.open(ROOT / t / 'raw' / f'conform_fill_{v}.png').convert('RGBA'))
        nz = (f[..., :3].max(axis=2) > 0) & (f[..., 3] > 0)
        ys, xs = np.nonzero(nz)
        uniq = np.unique(f[nz][:, :3], axis=0)
        print(t, v, 'fill px', nz.sum(), 'bbox', (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None,
              'colours', uniq[:6].tolist())
    cm = ROOT / t / 'raw' / 'conform_codex_mask_03_left.png'
    m = np.asarray(Image.open(cm).convert('L')) > 0
    ys, xs = np.nonzero(m)
    print(t, 'codex mask 03_left px', m.sum(), 'bbox', (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None)
