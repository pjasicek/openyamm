"""Upload views of the Water spirit's tiers from the HD masters (coordinator 2026-12-11):
- tier A 04_right: the faint ghost of the far hand's fingers sticking out by the hip (x 1224-1256, y 505-590) is
  cleared;
- tier B 01_front: the horizontal seam at y ~477 (where the scales start, x 680-880) is blended by a vertical blur
  weighted toward the seam row;
- every view: alpha below 16 cleared and RGB zeroed under alpha 0.
Usage: prep_masters.py <tier a|b|c> <out dir>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
tier, out = sys.argv[1], Path(sys.argv[2])
src = HERE / 'references_hd' / ('' if tier == 'a' else f'tier_{tier}')
out.mkdir(parents=True, exist_ok=True)
for name in ('01_front', '02_back', '03_left', '04_right'):
    a = np.asarray(Image.open(src / f'{name}.png').convert('RGBA')).astype(np.float32)
    if tier == 'a' and name == '04_right':
        ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        edge = 1224 + (ys - 505) * 0.06            # the body's right edge there leans slightly outward downwards
        ghost = (ys >= 505) & (ys <= 590) & (xs > edge) & (xs <= 1260)
        a[ghost, 3] = 0
    if tier == 'b' and name == '01_front':
        y0, y1, x0, x1 = 465, 490, 680, 880
        blur = ndimage.gaussian_filter1d(a[:, x0:x1, :3], 3.0, axis=0)
        w = np.clip(1 - np.abs(np.arange(a.shape[0]) - 477) / 12.0, 0, 1)[:, None, None]
        rows = slice(y0, y1)
        a[rows, x0:x1, :3] = a[rows, x0:x1, :3] * (1 - w[rows]) + blur[rows] * w[rows]
    a[a[..., 3] < 16, 3] = 0
    a[a[..., 3] == 0, :3] = 0
    Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8)).save(out / f'{name}.png')
    print('PREP', tier, name, '->', out / f'{name}.png')
