#!/usr/bin/env python3
"""Lane L8: set "head_lift" ([clip, root node]) in a pending row (rob_<id>_claude/work/row.json), atomically.

    set_head_lift.py <family> <clip> <root node>"""
import json
import os
import sys
from pathlib import Path

fam, clip, node = sys.argv[1:4]
p = Path(__file__).resolve().parents[2] / f'rob_{fam}_claude' / 'work' / 'row.json'
row = json.loads(p.read_text())
row['head_lift'] = [clip, node]
tmp = p.with_name('.row.json.tmp')
tmp.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n')
os.replace(tmp, p)
print('head_lift', fam, row['head_lift'])
