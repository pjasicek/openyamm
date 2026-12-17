#!/usr/bin/env python3
"""Lane L6: a tier's upload masters. Copies the five masters into <project>/requests/masters_<tier>/, clears alpha
below 16 to 0 and zeroes the RGB under alpha 0 (coordinator, 2026-12-11), applies the family's paint fixes (FIXES
below, from the reviewers' notes), writes review/masters/<tier>_fixes.png (before | after of each fixed spot) and
requests/retexture_body_<tier>.json (meshy-7, original UV, PBR, 4K, front/left/back/right; upload
texturing/uv_rob1_body_upload.glb).

Usage: l6_prep_masters.py <family> <tier> <masters dir relative to the project>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]


def best_shift(im, box, lo, hi):
    """Horizontal shift in [lo, hi] (negative: take pixels from the left) whose copy of the box matches the box's own
    rows best just above and below it (a periodic pattern such as a check keeps its phase)."""
    x0, y0, x1, y1 = box
    rows = list(range(max(0, y0 - 14), y0 - 2)) + list(range(y1 + 2, y1 + 14))
    ref = im[rows, x0:x1, :3].astype(float)
    best = None
    for s in range(lo, hi + 1):
        if x0 + s < 0 or x1 + s > im.shape[1]:
            continue
        err = np.abs(im[rows, x0 + s:x1 + s, :3].astype(float) - ref).mean()
        if best is None or err < best[0]:
            best = (err, s)
    return best[1]


def patch_shift(im, box, lo, hi):
    """Replaces the box by the same rows shifted horizontally by best_shift, feathered 3 px at the box's edges."""
    x0, y0, x1, y1 = box
    s = best_shift(im, box, lo, hi)
    src = im[y0:y1, x0 + s:x1 + s].astype(float)
    dst = im[y0:y1, x0:x1].astype(float)
    h, w = y1 - y0, x1 - x0
    fy = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
    fx = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    a = np.clip(np.minimum(fy, fx) / 3.0, 0, 1)[..., None]
    im[y0:y1, x0:x1] = (src * a + dst * (1 - a)).round().astype(np.uint8)
    return s


def conform(im, base, box):
    """Inside the box (a band of rows): paint that lies outside the base master's outline (base alpha < 16, dilated
    2 px) is cleared, and pixels inside the base outline (base alpha >= 128) that the new master leaves empty take
    the colour of the nearest painted pixel, so the mesh there gets the neighbouring paint (a hem drawn too high, a
    scalp drawn too low). Returns (cleared, filled) pixel counts."""
    from scipy import ndimage
    x0, y0, x1, y1 = box
    sub = im[y0:y1, x0:x1]
    b = base[y0:y1, x0:x1, 3]
    outside = ~ndimage.binary_dilation(b >= 16, iterations=2)
    clear = outside & (sub[..., 3] > 0)
    sub[clear, 3] = 0
    painted = sub[..., 3] >= 128
    empty = (b >= 128) & ~painted
    if empty.any() and painted.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~painted, return_indices=True)
        sub[empty, :3] = sub[iy[empty], ix[empty], :3]
        sub[empty, 3] = 255
    return int(clear.sum()), int(empty.sum())


BASE_MASTERS = {'servant': 'mm7_m274_claude/references_hd', 'devotee': 'mm6_sor1_codex/references_hd',
                'crossbowman': 'mm7_m154_claude/references_hd', 'prophet': 'mm7_m174_claude/references_hd'}

# family -> tier -> view -> [(kind, args)]: 'shift' a box (x0, y0, x1, y1) by the best horizontal shift in [lo, hi];
# 'clear' sets alpha 0 inside a box where a glow or stray paint lies outside the body.
FIXES = {
    ('servant', 'a'): {
        # r2: the second round buckle on the back belt (plain belt band there, as Maestro's back)
        '02_back': [('shift', (474, 586, 556, 666), (76, 89))],  # source right of the buckle (x > 550), inside the belt (x < 648)
    },
    ('devotee', 'a'): {
        # r2: hems drawn 10-21 px high (01, 02, 04), scalp 13-19 px low (03, 04), yellow glow below the hem (03, 04):
        # conform the head and hem bands to the base outline ('conform' fills from the nearest paint, clears outside)
        '01_front': [('conform', (0, 1200, 1024, 1536))],
        '02_back': [('conform', (0, 1200, 1024, 1536))],
        '03_left': [('conform', (0, 0, 1024, 260)), ('conform', (0, 1200, 1024, 1536))],
        '04_right': [('conform', (0, 0, 1024, 260)), ('conform', (0, 1200, 1024, 1536))],
    },
    ('crossbowman', 'c'): {
        # r3: 04's helmet paint runs about 23 px past the base outline at the crown
        '04_right': [('conform', (0, 0, 1024, 300))],
    },
}


def main():
    family, tier, src_rel = sys.argv[1:4]
    project = CREATURES / f'rob_{family}_claude'
    src = project / src_rel
    out = project / 'requests' / f'masters_{tier}'
    out.mkdir(parents=True, exist_ok=True)
    sheet = []
    fixes = FIXES.get((family, tier), {})
    for name in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
        im = np.array(Image.open(src / f'{name}.png').convert('RGBA'))
        before = im.copy()
        for kind, *args in fixes.get(name, []):
            box = args[0]
            if kind == 'shift':
                s = patch_shift(im, box, *args[1])
                print(f'{name}: box {box} filled from shift {s}')
            elif kind == 'conform':
                base = np.array(Image.open(CREATURES / BASE_MASTERS[family] / f'{name}.png').convert('RGBA'))
                assert base.shape == im.shape, (base.shape, im.shape)
                cleared, filled = conform(im, base, box)
                print(f'{name}: box {box} conformed: {cleared} px cleared outside the base, {filled} px filled')
            elif kind == 'clear':
                x0, y0, x1, y1 = box
                im[y0:y1, x0:x1, 3] = 0
                print(f'{name}: box {box} cleared')
            x0, y0, x1, y1 = box
            pad = 30
            cb = (max(0, x0 - pad), max(0, y0 - pad), min(im.shape[1], x1 + pad), min(im.shape[0], y1 + pad))
            pair = [Image.fromarray(a[cb[1]:cb[3], cb[0]:cb[2]]) for a in (before, im)]
            if pair[0].height > 140:  # a band: shown at 1/3 instead of x3
                pair = [q.resize((q.width // 9, q.height // 9)) for q in pair]
            sheet.append(pair)
        low = im[..., 3] < 16
        im[low, 3] = 0
        im[im[..., 3] == 0, :3] = 0
        Image.fromarray(im).save(out / f'{name}.png')
        print(name, f'{im.shape[1]}x{im.shape[0]}', 'alpha<16 cleared', int(low.sum()))
    if sheet:
        k = 3
        w = sum(max(p[0].width, 1) * 2 * k + 20 for p in sheet)
        h = max(p[0].height for p in sheet) * k
        img = Image.new('RGBA', (w, h), (0, 110, 0, 255))
        x = 0
        for a, b in sheet:
            for part in (a, b):
                part = part.resize((part.width * k, part.height * k), Image.NEAREST)
                img.alpha_composite(part, (x, 0))
                x += part.width
            x += 20
        (project / 'review' / 'masters').mkdir(parents=True, exist_ok=True)
        img.convert('RGB').save(project / 'review' / 'masters' / f'{tier}_fixes.png')
    req = {
        'model_url': '@file:texturing/uv_rob1_body_upload.glb',
        'multiview_image_urls': [f'@file:requests/masters_{tier}/{n}.png'
                                 for n in ('01_front', '03_left', '02_back', '04_right')],
        'ai_model': 'meshy-7', 'enable_original_uv': True, 'enable_pbr': True, 'texture_resolution': '4k',
        'target_formats': ['glb'],
    }
    path = project / 'requests' / f'retexture_body_{tier}.json'
    path.write_text(json.dumps(req, indent=1) + '\n')
    print('request', path)


main()
