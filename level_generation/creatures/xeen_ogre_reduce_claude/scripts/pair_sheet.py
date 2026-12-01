#!/usr/bin/env python3
"""Before/after sheets from shots.py output: for each skin a sheet of the given shots, each cell the installed render
(left) beside the candidate (right), plus an amplified difference strip (|before - after| x 4) under each pair.
Usage: pair_sheet.py <before dir> <after dir> <out png> <shot,shot,...> <tier,tier,...|all> [cell px] [title]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
bdir, adir, out, shots = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4].split(',')
tiers = sorted({p.name.split('__')[0] for p in bdir.glob('*__*.png')}) if sys.argv[5] == 'all' else sys.argv[5].split(',')
C = int(sys.argv[6]) if len(sys.argv) > 6 else 300; title = sys.argv[7] if len(sys.argv) > 7 else ''
DIFF = '--nodiff' not in sys.argv
rows = len(tiers); cols = len(shots)
H = C + (C // 2 if DIFF else 0) + 18
sheet = Image.new('RGB', (cols * (2 * C + 8), rows * H + 24), (20, 20, 20)); d = ImageDraw.Draw(sheet)
d.text((6, 5), title + '   (each pair: installed left, candidate right; under it |difference| x4)', fill=(255, 230, 120))
for r, t in enumerate(tiers):
    for c, s in enumerate(shots):
        a = Image.open(bdir / f'{t}__{s}.png').convert('RGB').resize((C, C)); b = Image.open(adir / f'{t}__{s}.png').convert('RGB').resize((C, C))
        x = c * (2 * C + 8); y = 24 + r * H
        d.text((x + 4, y + 2), f'{t}  {s}', fill=(230, 230, 230))
        sheet.paste(a, (x, y + 16)); sheet.paste(b, (x + C, y + 16))
        if DIFF:
            df = np.clip(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)) * 4, 0, 255).astype(np.uint8)
            sheet.paste(Image.fromarray(df).resize((C, C // 2)), (x + C // 2, y + 16 + C))
sheet.save(out); print('SHEET', out, sheet.size)
