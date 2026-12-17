"""Head masters for the per-tier head retextures (references_hd/head/<tier>/clean, passed 3/3 with notes, 2026-12-11)
into requests/head_masters_<t>/ with the reviewers' fixes:
- every tier: RGB zeroed where alpha is 0 (Meshy upload rule); alpha otherwise untouched;
- B 01_front: the stray corner blob (0,0)-(4,4) (alpha up to 153) set to alpha 0;
- A: the strong vertical dome highlight toned down before projection (it would bake as four shine stripes): on the
  dome (rows above the brim, per view) each row's luminance above its own DOME_PCT percentile is compressed by
  DOME_KEEP (colour scaled, hue kept), feathered over FEATHER rows above the brim.
Writes requests/head_masters_<t>/{01_front,02_back,03_left,04_right}.png and review/head/prep_<t>.png (before/after).
Usage: prep_head_masters.py a b c"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
SRC = {'a': HERE / 'references_hd' / 'head' / 'clean', 'b': HERE / 'references_hd' / 'head' / 'tier_b' / 'clean',
       'c': HERE / 'references_hd' / 'head' / 'tier_c' / 'clean'}
VIEWS = ('01_front', '02_back', '03_left', '04_right')
BRIM_TOP_A = {'01_front': 518, '02_back': 522, '03_left': 538, '04_right': 518}   # first brim row, read off grid_a.png
DOME_PCT, DOME_KEEP, FEATHER = 45, 0.35, 12


def tone_dome(rgba, brim):
    rgb = rgba[..., :3].astype(np.float64) / 255
    a = rgba[..., 3]
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    out = rgb.copy()
    rows = np.flatnonzero((a > 200).any(1))
    base = np.full(rgba.shape[0], np.nan)
    for y in range(rows.min(), brim):
        sel = a[y] > 200
        if sel.sum() > 20:
            base[y] = np.percentile(lum[y, sel], DOME_PCT)
    ok = np.isfinite(base)
    base[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), base[ok])
    base = ndimage.uniform_filter1d(base, 15)
    for y in range(rows.min(), brim):
        w = min(1.0, (brim - y) / FEATHER)
        excess = np.maximum(lum[y] - base[y], 0)
        target = lum[y] - excess * (1 - DOME_KEEP) * w
        out[y] *= (target / np.maximum(lum[y], 1e-4))[:, None]
    res = rgba.copy()
    res[..., :3] = np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)
    return res


for t in sys.argv[1:]:
    dst = HERE / 'requests' / f'head_masters_{t}'
    dst.mkdir(parents=True, exist_ok=True)
    pairs = []
    for v in VIEWS:
        im = np.asarray(Image.open(SRC[t] / f'{v}.png').convert('RGBA')).copy()
        before = im.copy()
        if t == 'b' and v == '01_front':
            print('B 01_front corner alpha max before', int(im[:5, :5, 3].max()))
            im[:5, :5, 3] = 0
        if t == 'a':
            im = tone_dome(im, BRIM_TOP_A[v])
        im[im[..., 3] == 0, :3] = 0
        Image.fromarray(im).save(dst / f'{v}.png')
        lum0 = before[..., :3].astype(float).mean(2)[before[..., 3] > 200]
        lum1 = im[..., :3].astype(float).mean(2)[im[..., 3] > 200]
        print(t, v, 'alpha0 px', int((im[..., 3] == 0).sum()), 'lum p99 %.0f -> %.0f' % (np.percentile(lum0, 99),
                                                                                       np.percentile(lum1, 99)))
        pairs.append((before, im))
    tiles = []
    for b, a in pairs:
        for x in (b, a):
            bg = Image.new('RGBA', (x.shape[1], x.shape[0]), (90, 90, 90, 255))
            bg.alpha_composite(Image.fromarray(x))
            tiles.append(bg.convert('RGB').resize((x.shape[1] // 3, x.shape[0] // 3)))
    w, h = tiles[0].size
    sheet = Image.new('RGB', (4 * w, 2 * h))
    for i in range(4):
        sheet.paste(tiles[2 * i], (i * w, 0))
        sheet.paste(tiles[2 * i + 1], (i * w, h))
    sheet.save(HERE / 'review' / 'head' / f'prep_{t}.png')
print('WROTE', [str(HERE / 'requests' / f'head_masters_{t}') for t in sys.argv[1:]])
