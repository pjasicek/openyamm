#!/usr/bin/env python3
"""Lane L6: in the composite's viewer/families.json, put the soldier row right after the cerberus row so the
"Wave 1 · R" group shows once in the page's list (publish_row.py appends new rows at the end). Atomic write."""
import json
import os
from pathlib import Path

PATH = Path(__file__).resolve().parents[2] / 'rise_of_baa' / 'viewer' / 'families.json'
data = json.loads(PATH.read_text())
rows = data['families']
soldier = next(r for r in rows if r['id'] == 'soldier')
rows.remove(soldier)
rows.insert([r['id'] for r in rows].index('cerberus') + 1, soldier)
tmp = PATH.with_name('.families.json.tmp')
tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, PATH)
print([r['id'] for r in rows])
