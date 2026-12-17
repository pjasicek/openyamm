"""Eye paint views per tier (texturing/views_<tier>_<rev>/{01_front,02_back,03_left,04_right}.png), after the
coordinator's reviewer notes (2026-12-11):
- every view: alpha < 16 -> 0, faint islands cleared, RGB zeroed under alpha 0;
- tier C: the inner tentacles' tips are long yellow in 01 but violet with short yellow points in 02; the front wins, so
  the inner tips are masked out of 02_back (x 330-720, y >= 1230).
Tier B is C's paint with an orange ramp (no views of its own). Usage: prep_views.py <rev>"""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rev = sys.argv[1]
SRC = {'a': 'references_hd', 'c': 'references_hd/tier_c'}
VIEWS = ('01_front', '02_back', '03_left', '04_right')


def clean(im):
    a = im[..., 3].astype(np.int32)
    a[a < 16] = 0
    lab, _ = ndimage.label(a >= 128)
    sizes = np.bincount(lab.ravel())[1:]
    big = np.where(sizes >= 0.01 * sizes.max())[0] + 1
    lab2, _ = ndimage.label(a > 0, structure=np.ones((3, 3)))
    ids = np.unique(lab2[np.isin(lab, big)])
    a[~np.isin(lab2, ids[ids > 0])] = 0
    im[..., 3] = a
    return im


for tier, folder in SRC.items():
    out = os.path.join(HERE, 'texturing', f'views_{tier}_{rev}')
    os.makedirs(out, exist_ok=True)
    for v in VIEWS:
        im = clean(np.asarray(Image.open(os.path.join(HERE, folder, v + '.png')).convert('RGBA')).copy())
        H, W = im.shape[:2]
        mask = np.zeros((H, W), bool)
        if tier == 'c' and v == '02_back':
            mask[1230:, 330:720] = True
        n = int((mask & (im[..., 3] > 0)).sum())
        im[mask, 3] = 0
        im[im[..., 3] == 0, :3] = 0
        Image.fromarray(im).save(os.path.join(out, v + '.png'))
        print('VIEW', tier, v, 'opaque', int((im[..., 3] > 0).sum()), 'masked', n)
