#!/usr/bin/env python3
"""Lane L6: head masters for the per-tier head retextures, from L1's passed head masters into the request folders
(rob_soldier_claude/scripts/prep_head_masters.py per family, without the Soldier's helmet fixes):
- source: <project>/references_hd/head/ for tier a, references_hd/head/tier_<t>/ for b and c; a clean/ subfolder
  there wins when it exists;
- RGB zeroed where alpha < 16 (Meshy upload rule, as the body masters); alpha untouched;
- writes requests/head_masters_<t>/{01_front,02_back,03_left,04_right}.png (what requests/retexture_head_<t>.json
  names) and review/head/prep_<t>.png (source over the request copy, on grey).
- --zero-grey (prophet, L1's note): the flat opaque mid-grey fill of parts outside the head set (the cut sun crown's
  rays) made transparent: connected regions of 1500 px or more of low-saturation grey (channel spread <= 10, value
  90-170) lose their alpha (and RGB), grown 2 px into their anti-aliased rim; then visible pieces under 2 % of the
  largest one (the rays' outline strokes) too.
Usage: l6_prep_head_masters.py <family> <tier> [<tier> ...] [--zero-grey]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path(__file__).resolve().parents[2]
VIEWS = ('01_front', '02_back', '03_left', '04_right')
args = [a for a in sys.argv[1:] if a != '--zero-grey']
zero_grey = '--zero-grey' in sys.argv
family, tiers = args[0], args[1:]
HERE = CREATURES / f'rob_{family}_claude'


def source(t):
    d = HERE / 'references_hd' / 'head'
    if t != 'a':
        d = d / f'tier_{t}'
    return d / 'clean' if (d / 'clean').is_dir() else d


(HERE / 'review' / 'head').mkdir(parents=True, exist_ok=True)
for t in tiers:
    src = source(t)
    missing = [v for v in VIEWS if not (src / f'{v}.png').exists()]
    if missing:
        raise SystemExit(f'{family} {t}: {src} lacks {missing}')
    dst = HERE / 'requests' / f'head_masters_{t}'
    dst.mkdir(parents=True, exist_ok=True)
    tiles = []
    for v in VIEWS:
        before = np.asarray(Image.open(src / f'{v}.png').convert('RGBA'))
        im = before.copy()
        greyed = 0
        if zero_grey:
            rgb = im[..., :3].astype(int)
            grey = (rgb.max(-1) - rgb.min(-1) <= 10) & (rgb.mean(-1) >= 90) & (rgb.mean(-1) <= 170) & (im[..., 3] > 0)
            lab, n = ndimage.label(grey)
            sizes = np.bincount(lab.ravel())
            big = np.isin(lab, np.nonzero(sizes >= 1500)[0][1:] if n else [])
            big = ndimage.binary_dilation(big, iterations=2) & (im[..., 3] > 0) & (rgb.max(-1) - rgb.min(-1) <= 40)
            im[big, 3] = 0
            # the rays' darker outline strokes stay as loose specks: visible pieces under 2 % of the largest go too
            lab, n = ndimage.label(im[..., 3] >= 16)
            sizes = np.bincount(lab.ravel())
            sizes[0] = 0
            loose = np.isin(lab, np.nonzero((sizes > 0) & (sizes < 0.02 * sizes.max()))[0])
            im[loose, 3] = 0
            greyed = int(big.sum() + loose.sum())
        clear = im[..., 3] < 16
        im[clear, :3] = 0
        Image.fromarray(im).save(dst / f'{v}.png')
        print(family, t, v, src.relative_to(HERE), im.shape[1], 'x', im.shape[0], 'RGB zeroed', int(clear.sum()),
              'px, opaque (alpha >= 250)', int((im[..., 3] >= 250).sum()), 'grey made clear', greyed)
        for x in (before, im):
            bg = Image.new('RGBA', (x.shape[1], x.shape[0]), (90, 90, 90, 255))
            bg.alpha_composite(Image.fromarray(x))
            tiles.append(bg.convert('RGB').resize((x.shape[1] // 3, x.shape[0] // 3)))
    w, h = tiles[0].size
    sheet = Image.new('RGB', (4 * w, 2 * h))
    for i in range(4):
        sheet.paste(tiles[2 * i].resize((w, h)), (i * w, 0))
        sheet.paste(tiles[2 * i + 1].resize((w, h)), (i * w, h))
    sheet.save(HERE / 'review' / 'head' / f'prep_{t}.png')
    print('WROTE', dst)
