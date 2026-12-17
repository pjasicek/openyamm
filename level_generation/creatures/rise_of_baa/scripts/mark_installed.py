#!/usr/bin/env python3
"""Lane L8: set families.json rows to installed (status and flag) or to another status, and keep a dated note in the
row's summary. Read by the composite viewer and by rob_review_viewer.py (an installed row's viewer bakes the engine
source assets_source/engine/models/<stem>.glb).

    mark_installed.py installed <family> [...]
    mark_installed.py status <status> <note> <family> [...]"""
import json
import os
import sys
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / 'viewer' / 'families.json'
data = json.loads(PATH.read_text())
rows = {r['id']: r for r in data['families']}
if sys.argv[1] == 'installed':
    for fam in sys.argv[2:]:
        r = rows[fam]
        r['installed'] = True
        r['status'] = 'installed'
        note = 'Installed 2026-12-10 (user approved the T pilot) as assets_source/engine/models/' + r['stem'] + '.glb. '
        if not r['summary'].startswith('Installed'):
            r['summary'] = note + r['summary']
else:
    status, note = sys.argv[2], sys.argv[3]
    for fam in sys.argv[4:]:
        r = rows[fam]
        r['status'] = status
        if not r['summary'].startswith(note):
            r['summary'] = note + ' ' + r['summary']
tmp = PATH.with_name('.families.json.tmp')
tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, PATH)  # atomic: the composite page may be reading it
print('WROTE', PATH)
