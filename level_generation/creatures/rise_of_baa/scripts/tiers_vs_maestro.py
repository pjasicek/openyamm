#!/usr/bin/env python3
"""Rise of Baa (lane L8): review/tiers_vs_maestro.png for a family: per tier one row, Maestro's standing frame (stand
frame a, views 0 front, 1 three-quarter front, 2 side) beside our viewer shot of the same view, each cropped to its
figure and scaled to the same figure height, so colour and proportion compare directly.

    tiers_vs_maestro.py <family id> <view pairs> [--height 300]
    view pairs: maestro view index = shot name suffix, e.g. 0=standing_front 1=standing_quarter 2=standing_right

Shots come from <project>/review/shots/<prefix>_<tier letter>_<suffix>.png with prefix = the family's "shot_prefix"
(default its id). The figure in a shot is what differs from the viewer's background by more than the grid lines do,
opened by 5 px so the grid and stray pixels drop out."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROB = Path(__file__).resolve().parents[1]
CREATURES = ROB.parent
BG = np.array([0x59, 0x5c, 0x60])


def crop_maestro(path):
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im)[..., 3] > 0
    ys, xs = np.nonzero(a)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def crop_shot(path):
    im = Image.open(path).convert('RGB')
    arr = np.asarray(im).astype(int)
    fg = np.abs(arr - BG).max(-1) > 24
    fg[-60:, :] = False                               # the badge
    fg[:30, :] = False                                # the page edge above the stage
    m = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    ys, xs = np.nonzero(np.asarray(m) > 0)
    pad = 4
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), min(ys.max() + pad, im.height))
    rgba = im.convert('RGBA').crop(box)
    return rgba


def fit(im, height, max_width):
    s = height / im.height
    if im.width * s > max_width:
        s = max_width / im.width
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('family')
    ap.add_argument('pairs', nargs='+')
    ap.add_argument('--height', type=int, default=260)
    ap.add_argument('--tiers', help='only these tier letters (e.g. ab: rob_zombie.glb without the Plague Zombie row)')
    a = ap.parse_args()
    row = next((r for r in json.loads((ROB / 'viewer/families.json').read_text())['families']
                if r['id'] == a.family), None)
    if row is None:  # a candidate not yet published (publish_row.py): its project's work/row.json
        row = json.loads((ROB.parent / f'rob_{a.family}_claude' / 'work' / 'row.json').read_text())
    project = CREATURES / row['dir']
    prefix = row.get('shot_prefix', row['id'])
    pairs = [p.split('=') for p in a.pairs]
    if a.tiers:
        row = dict(row, tiers=[t for t in row['tiers'] if t['skin'].rsplit('_', 1)[-1] in a.tiers])
    cell_w = int(a.height * 1.9)
    label_h = 20
    W = len(pairs) * 2 * (cell_w + 8) + 8
    H = len(row['tiers']) * (a.height + label_h + 10) + 30
    sheet = Image.new('RGB', (W, H), (0x59, 0x5c, 0x60))
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), f'{row["name"]} ({row["stem"]}): Maestro stand frame a (left of each pair) vs our viewer shot '
                   f'(right), same figure height', fill=(255, 255, 200))
    y = 30
    for tier in row['tiers']:
        letter = tier['skin'].rsplit('_', 1)[-1]
        x = 8
        for view, suffix in pairs:
            set_dir = ROB / 'native' / tier['maestro'] / 'stand'
            m = fit(crop_maestro(next(set_dir.glob(f'{tier["maestro"]}sa{view}.png'))), a.height, cell_w)
            s = fit(crop_shot(project / 'review/shots' / f'{prefix}_{letter}_{suffix}.png'), a.height, cell_w)
            for im, label in ((m, f'{tier["maestro"]} view {view}'), (s, f'{tier["skin"]} {suffix}')):
                d.text((x, y), label, fill=(220, 230, 255))
                sheet.paste(im, (x + (cell_w - im.width) // 2, y + label_h + a.height - im.height), im)
                x += cell_w + 8
        d.text((8, y + label_h + a.height - 12), tier['label'], fill=(255, 255, 160))
        y += a.height + label_h + 10
    out = project / 'review/tiers_vs_maestro.png'
    sheet.save(out)
    print('WROTE', out, sheet.size)


if __name__ == '__main__':
    main()
