"""Reviewer 2: how far the master horn end overlaps input forehead skin (04 and 03), per column."""
from pathlib import Path

import numpy as np
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')


def rgba(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.int32)


def is_skin(im):
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    return (im[..., 3] > 127) & (r > 55) & (g < 0.5 * r) & (b < 0.6 * r)


def is_horn(im):
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    return (im[..., 3] > 127) & (r > 90) & (g > 0.7 * r) & (b > 0.5 * r) & (b < g)


for v, (x0, x1, y0, y1) in (('04_right', (600, 730, 520, 640)), ('03_left', (294, 424, 520, 640))):
    m = rgba(HEAD / f'{v}.png')
    r = rgba(HEAD / 'input_renders' / f'{v}.png')
    over = is_horn(m) & is_skin(r)
    sub = over[y0:y1, x0:x1]
    cols = []
    for x in range(x0, x1, 10):
        col = over[y0:y1, x:x + 10].any(axis=1)
        ys = np.nonzero(col)[0]
        cols.append((x, int(ys.size)))
    # bottom of horn per column in input and master
    hr = is_horn(r)
    hm = is_horn(m)
    bottoms = []
    for x in range(x0 + 5, x1, 10):
        yr = np.nonzero(hr[y0:y1, x])[0]
        ym = np.nonzero(hm[y0:y1, x])[0]
        bottoms.append((x, int(yr.max() + y0) if yr.size else None, int(ym.max() + y0) if ym.size else None))
    print(v, 'master horn over input skin px', int(sub.sum()))
    print('  rows per 10-px column band', cols)
    print('  horn bottom y (x, input, master)', bottoms)
