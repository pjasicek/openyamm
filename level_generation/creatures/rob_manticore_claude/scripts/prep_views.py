"""Manticore body paint views per tier (texturing/views_<tier>_v1/{01_front,02_back,03_left,04_right}.png), after the
coordinator's reviewer notes (2026-12-11):
- every view: alpha < 16 -> 0, faint islands cleared, RGB zeroed under alpha 0 (clean_upload.py's rule);
- tier B: 04_right draws more tail segments than 00-03, so the tail is masked out of 04 (it takes the other views'
  paint): the arc above the back (x < 825, y < 437) and the red base segments beside the rump (x 180-395, y < 600);
- tier C: the side views draw small round lion ears where the mesh (and 01/02) has tall pointed ones, painting the ear
  tips as mane: the ear area is masked out of 03 and 04 (ellipses around the ear, extended upward), so the ears take
  the front and back views' paint.
Usage: prep_views.py <rev>"""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rev = sys.argv[1]
SRC = {'a': 'references_hd', 'b': 'references_hd/tier_b', 'c': 'references_hd/tier_c'}
VIEWS = ('01_front', '02_back', '03_left', '04_right')


def clean(im):
    a = im[..., 3].astype(np.int32)
    a[a < 16] = 0
    core = a >= 128
    lab, _ = ndimage.label(core)
    sizes = np.bincount(lab.ravel())[1:]
    big = np.where(sizes >= 0.01 * sizes.max())[0] + 1
    lab2, _ = ndimage.label(a > 0, structure=np.ones((3, 3)))
    ids = np.unique(lab2[np.isin(lab, big)])
    keep = np.isin(lab2, ids[ids > 0])
    a[~keep] = 0
    im[..., 3] = a
    return im


def ellipse(shape, cx, cy, rx, ry):
    yy, xx = np.mgrid[:shape[0], :shape[1]]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


for tier, folder in SRC.items():
    out = os.path.join(HERE, 'texturing', f'views_{tier}_{rev}')
    os.makedirs(out, exist_ok=True)
    for v in VIEWS:
        im = np.asarray(Image.open(os.path.join(HERE, folder, v + '.png')).convert('RGBA')).copy()
        im = clean(im)
        H, W = im.shape[:2]
        mask = np.zeros((H, W), bool)
        if tier == 'b' and v == '04_right':
            yy, xx = np.mgrid[:H, :W]
            mask = ((xx < 825) & (yy < 437)) | ((xx >= 180) & (xx < 395) & (yy < 600))
        if tier == 'c' and v in ('03_left', '04_right'):
            cx = 410 if v == '03_left' else 1200
            mask = ellipse((H, W), cx, 300, 85, 125)
        n = int((mask & (im[..., 3] > 0)).sum())
        im[mask, 3] = 0
        im[im[..., 3] == 0, :3] = 0
        Image.fromarray(im).save(os.path.join(out, v + '.png'))
        print('VIEW', tier, v, 'opaque', int((im[..., 3] > 0).sum()), 'masked', n)
