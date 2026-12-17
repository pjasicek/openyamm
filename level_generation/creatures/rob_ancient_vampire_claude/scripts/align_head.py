#!/usr/bin/env python3
"""02_back: the head and ears sit 10-13 px off the base (reviewers; orchestrator 2026-12-11: align the ears by
landmarks). The rows above the collar (y < CUT, the head and ears, which the collar does not cover in the back view)
are shifted by the integer offset that best matches the base master's alpha there (IoU over a +-24 px search); the
vacated pixels keep their original paint only where the base figure is (else alpha 0).
Usage: align_head.py <src dir> <out dir> [view 02_back] [cut 218]; copies the other views; sheet review/masters_prep/head_<view>.png"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
src, out = Path(sys.argv[1]), Path(sys.argv[2])
view = sys.argv[3] if len(sys.argv) > 3 else '02_back'
CUT = int(sys.argv[4]) if len(sys.argv) > 4 else 218
out.mkdir(parents=True, exist_ok=True)
for v in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    if not (out / f'{v}.png').exists() or v == view:
        shutil.copyfile(src / f'{v}.png', out / f'{v}.png')
m = np.asarray(Image.open(src / f'{view}.png').convert('RGBA'))
hsv = np.asarray(Image.fromarray(m[..., :3]).convert('HSV')).astype(np.float64) / 255
collar = (hsv[..., 0] * 360 >= 12) & (hsv[..., 0] * 360 <= 50) & (hsv[..., 1] >= 0.35)
skin = (m[..., 3] > 0) & ~collar
skin[CUT:] = False
b = np.asarray(Image.open(HERE.parent / 'mm9_nosferatu_claude' / 'references_hd' / f'{view}.png').convert('RGBA'))
mh, bh = (m[:CUT, :, 3] > 127) & skin[:CUT], b[:CUT, :, 3] > 127
best = (-1, 0, 0)
for dy in range(-24, 25):
    for dx in range(-24, 25):
        s = np.roll(np.roll(mh, dy, 0), dx, 1)
        iou = (s & bh).sum() / max((s | bh).sum(), 1)
        if iou > best[0]:
            best = (iou, dx, dy)
iou0 = (mh & bh).sum() / (mh | bh).sum()
iou, dx, dy = best
res = m.copy()
head = np.where(skin[..., None], m, 0).astype(np.uint8)
head = np.roll(np.roll(head, dy, 0), dx, 1)
newskin = head[..., 3] > 0
gap = skin & ~newskin
res[gap & ~(b[..., 3] > 127)] = 0                    # vacated skin outside the base's head: transparent
sel = newskin & ~(collar & (m[..., 3] > 127))        # the shifted head goes behind the collar
res[sel] = head[sel]
Image.fromarray(res).save(out / f'{view}.png')
print(view, 'IoU above the cut', round(float(iou0), 3), '->', round(float(iou), 3), 'shift dx dy', dx, dy)
tiles = []
for arr in (m, res, b):
    bg = Image.new('RGBA', (m.shape[1], m.shape[0]), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(arr))
    tiles.append(bg.crop((330, 0, 700, CUT + 60)).convert('RGB'))
sheet = Image.new('RGB', (tiles[0].width * 3 + 16, tiles[0].height), (30, 30, 30))
for i, t in enumerate(tiles):
    sheet.paste(t, (i * (t.width + 8), 0))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2))
sheet.save(HERE / 'review' / 'masters_prep' / f'head_{view}.png')
