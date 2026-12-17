#!/usr/bin/env python3
"""review/vs_maestro_<t>.png: one tier at Maestro's five stand views (frame a, views 0-4), Maestro's frame beside our
viewer shot of the same view, cropped to the figure and scaled to the same figure height (crop and fit from
rise_of_baa/scripts/tiers_vs_maestro.py; this family has no families.json row, L8 owns that file).
Shots: review/shots/vm_<t>_<view>.png. Usage: vs_maestro.py <tier letter> <maestro set> [--height 300]"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
ROB = HERE.parent / 'rise_of_baa'
sys.path.insert(0, str(ROB / 'scripts'))
from tiers_vs_maestro import crop_maestro, crop_shot, fit  # noqa: E402

VIEWS = ['front', 'quarter', 'right', 'rear', 'back']
ap = argparse.ArgumentParser()
ap.add_argument('tier')
ap.add_argument('maestro')
ap.add_argument('--height', type=int, default=300)
a = ap.parse_args()
cell_w = int(a.height * 1.0)
label_h = 20
W = len(VIEWS) * 2 * (cell_w + 8) + 8
H = a.height + label_h + 40
sheet = Image.new('RGB', (W, H), (0x59, 0x5c, 0x60))
d = ImageDraw.Draw(sheet)
d.text((8, 6), f'{HERE.name} {a.tier} vs Maestro {a.maestro}: stand frame a (left of each pair) vs our viewer shot '
               f'(right), same figure height', fill=(255, 255, 200))
x, y = 8, 26
for view, name in enumerate(VIEWS):
    m = fit(crop_maestro(ROB / 'native' / a.maestro / 'stand' / f'{a.maestro}sa{view}.png'), a.height, cell_w)
    s = fit(crop_shot(HERE / 'review' / 'shots' / f'vm_{a.tier}_{name}.png'), a.height, cell_w)
    for im, label in ((m, f'{a.maestro} view {view}'), (s, f'ours {name}')):
        d.text((x, y), label, fill=(220, 230, 255))
        sheet.paste(im, (x + (cell_w - im.width) // 2, y + label_h + a.height - im.height), im)
        x += cell_w + 8
out = HERE / 'review' / f'vs_maestro_{a.tier}.png'
sheet.save(out)
print('WROTE', out, sheet.size)
