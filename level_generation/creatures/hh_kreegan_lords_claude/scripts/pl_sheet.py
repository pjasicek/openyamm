#!/usr/bin/env python3
"""Compose work/body/sheet/*.png into review/pitlord_clips_sheet.png (one row per clip, labelled)."""
import collections
import os

from PIL import Image, ImageDraw

from pl_common import PROJECT, WORK

rows = collections.OrderedDict()
for f in sorted(os.listdir(WORK / 'sheet')):
    _, clip, t = f[:-4].split('_', 1)[0], f[4:].rsplit('_', 1)[0], f[:-4].rsplit('_', 1)[1]
    rows.setdefault(clip, []).append((t, WORK / 'sheet' / f))
cw, ch = 240, 320
sheet = Image.new('RGB', (110 + cw * 6, ch * len(rows)), (30, 30, 32))
d = ImageDraw.Draw(sheet)
for r, (clip, items) in enumerate(rows.items()):
    d.text((6, r * ch + ch // 2), clip, fill=(230, 230, 230))
    for c, (t, path) in enumerate(items):
        im = Image.open(path).convert('RGB').resize((cw, ch))
        sheet.paste(im, (110 + c * cw, r * ch))
        d.text((114 + c * cw, r * ch + 4), f't={t}', fill=(255, 255, 0))
out = PROJECT / 'review/pitlord_clips_sheet.png'
out.parent.mkdir(exist_ok=True)
sheet.save(out)
print(out)
