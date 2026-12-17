"""Reviewer 2: where the partial alpha sits, what colour it carries, and the tiny islands."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
for v in ('01_front', '00_three_quarter', '03_left', '02_back', '04_right'):
    m = np.asarray(Image.open(HEAD / f'{v}.png').convert('RGBA')).astype(np.int32)
    r = np.asarray(Image.open(HEAD / 'input_renders' / f'{v}.png').convert('RGBA')).astype(np.int32)
    a = m[..., 3]
    full = a == 255
    part = (a > 0) & (a < 255)
    outside = a == 0
    d_out = ndimage.distance_transform_edt(~outside)  # distance to nearest transparent px
    hist = np.bincount(np.minimum(d_out[part].astype(int), 6), minlength=7)
    same_alpha = bool((a == r[..., 3]).all())
    lum_part = m[..., :3][part].mean(0).round(0).tolist()
    # partial alpha pixels with both full-alpha neighbours far away (haze)
    d_full = ndimage.distance_transform_edt(~full)
    haze = part & (d_full > 2)
    lab, n = ndimage.label(a > 0, structure=np.ones((3, 3), bool))
    sizes = np.bincount(lab.ravel())
    small = [(int(i), int(sizes[i])) for i in range(1, n + 1) if sizes[i] < 50]
    small_info = []
    for i, s in small:
        ys, xs = np.nonzero(lab == i)
        small_info.append((s, int(xs.mean()), int(ys.mean()), int(a[lab == i].max())))
    print(f'{v}: alpha identical to input={same_alpha}; partial={int(part.sum())}, dist-to-transparent hist '
          f'{hist.tolist()}; mean RGB of partial {lum_part}; partial >2px from opaque={int(haze.sum())}; '
          f'small islands (size,x,y,maxalpha) {small_info}')
