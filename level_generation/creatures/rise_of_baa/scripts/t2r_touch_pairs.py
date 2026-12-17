#!/usr/bin/env python3
"""T -> R phase, lane B1: before/after sheets of a paint touch-up between two R candidates: the previous candidate's
shots (a folder saved from review/t2r/shots/) above the current review/t2r/shots/, for the shot names containing a
filter (default "head"), one sheet per tier: review/t2r/touch_<label>_<t>.png.
Usage: t2r_touch_pairs.py <family> <prev shots dir> <label> [tiers abc] [filter head]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

CREATURES = Path(__file__).resolve().parents[2]
fam, prev, label = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
tiers = sys.argv[4] if len(sys.argv) > 4 else 'abc'
flt = sys.argv[5] if len(sys.argv) > 5 else 'head'
P = CREATURES / f'rob_{fam}_claude'
cur = P / 'review' / 't2r' / 'shots'
for t in tiers:
    names = sorted(p.name for p in prev.glob(f'{fam}_{t}_*.png') if flt in p.name and (cur / p.name).exists())
    if not names:
        print('no shots for tier', t)
        continue
    pairs = [(Image.open(prev / n).convert('RGB'), Image.open(cur / n).convert('RGB')) for n in names]
    w = 640
    h = max(int(im.height * w / im.width) for p in pairs for im in p)
    sheet = Image.new('RGB', (len(pairs) * w, 2 * (h + 18) + 22), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    dr.text((6, 4), f'rob_{fam} skin {t}: R candidate before the touch-up (top) vs after ({label}, bottom)',
            fill=(255, 255, 255))
    for i, (b, a) in enumerate(pairs):
        for j, (im, tag) in enumerate(((b, 'before touch-up'), (a, 'after touch-up'))):
            y = 22 + j * (h + 18)
            dr.text((i * w + 4, y + 2), f'{tag}: {names[i][:-4]}', fill=(255, 255, 120))
            sheet.paste(im.resize((w, int(im.height * w / im.width))), (i * w, y + 18))
    out = P / 'review' / 't2r' / f'touch_{label}_{t}.png'
    sheet.save(out)
    print('WROTE', out, sheet.size)
