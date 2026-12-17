#!/usr/bin/env python3
"""Lane L8: copy a family's pending row (rob_<id>_claude/work/row.json) into the composite's viewer/families.json,
replacing a published row with the same id. Run once the family's viewer is built and check_viewer.mjs passed on it;
then run check_composite.mjs. Atomic write.

    publish_row.py <family id> [...]"""
import json
import os
import sys
from pathlib import Path

ROB = Path(__file__).resolve().parents[1]
PATH = ROB / 'viewer' / 'families.json'
data = json.loads(PATH.read_text())
for fid in sys.argv[1:]:
    row = json.loads((ROB.parent / f'rob_{fid}_claude' / 'work' / 'row.json').read_text())
    assert row['id'] == fid
    viewer = ROB.parent / row['dir'] / 'review' / 'viewer' / 'manifest.json'
    if not viewer.exists():
        raise SystemExit(f'{fid}: no viewer yet ({viewer}); build it first')
    ids = [r['id'] for r in data['families']]
    if fid in ids:
        data['families'][ids.index(fid)] = row
    else:
        data['families'].append(row)
    print('PUBLISHED', fid)
tmp = PATH.with_name('.families.json.tmp')
tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, PATH)
