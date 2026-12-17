#!/usr/bin/env python3
"""Fill a family's pending row (work/row.json) from an updates file: numbers, summary, look, default_clip, per-skin
tier colours ("colours": {"<skin>": "..."}) and the pics (tiers_vs_maestro first, the silhouette entry kept, one
shots sheet per tier). Written with a temp file and a rename.

    fill_row.py <project dir> <updates.json>"""
import json
import os
import sys
from pathlib import Path

proj = Path(sys.argv[1])
upd = json.loads(Path(sys.argv[2]).read_text())
path = proj / 'work' / 'row.json'
row = json.loads(path.read_text())
for key in ('numbers', 'summary', 'look', 'default_clip'):
    if key in upd:
        row[key] = upd[key]
for tier in row['tiers']:
    tier['colours'] = upd['colours'][tier['skin']]
sil = [p for p in row['pics'] if p[0] == 'review/silhouette_vs_maestro.png']
pics = [['review/tiers_vs_maestro.png', "Maestro vs ours, every tier: front, three-quarter, side"]] + sil
for tier in row['tiers']:
    letter = tier['skin'][-1]
    pics.append([f'review/shots_sheet_{letter}.png', f'Tier {letter.upper()}: viewer shots'])
row['pics'] = pics
tmp = path.with_suffix('.json.tmp')
tmp.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, path)
print('WROTE', path)
