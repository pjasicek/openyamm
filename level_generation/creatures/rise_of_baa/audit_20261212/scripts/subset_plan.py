#!/usr/bin/env python3
"""A family's audit plan cut to some topics or shot names (fix lanes' before/after panels; capture.mjs takes it).
    subset_plan.py <family> <out plan.json> <topic or shot-name prefix>[,...] [--viewer <repo-relative viewer dir>]"""
import json
import sys
from pathlib import Path

AUDIT = Path(__file__).resolve().parents[1]
fam, out, keys = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
plan = json.loads((AUDIT / fam / 'plan.json').read_text())
if '--viewer' in sys.argv:
    plan['viewer'] = sys.argv[sys.argv.index('--viewer') + 1]
for t in plan['tiers']:
    t['shots'] = [s for s in t['shots'] if s['topic'] in keys or any(s['name'].startswith(k) for k in keys)]
Path(out).write_text(json.dumps(plan, indent=1))
print('SUBSET', fam, sum(len(t['shots']) for t in plan['tiers']), 'shots ->', out)
