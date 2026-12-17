#!/usr/bin/env python3
"""run_gates rows against a previous export's (fix lane rob_fix_anim, 2026-12-12): FAIL rows new in the second file and
FAIL rows gone, keyed by every field of a row except its measured values, counted by gate id.
    fix_gate_diff.py <old gates.json> <new gates.json>"""
import collections
import json
import sys

VALUE_KEYS = {'status', 'value', 'values', 'measured', 'measurement', 'threshold', 'thresholds', 'detail', 'details',
              'message', 'evidence', 'worst', 'margin', 'seconds'}


def rows(path):
    gates = json.load(open(path))['gates']
    out = {}
    for g in gates:
        key = json.dumps({k: v for k, v in g.items() if k not in VALUE_KEYS}, sort_keys=True)
        out[key] = g
    return out


old, new = rows(sys.argv[1]), rows(sys.argv[2])
print('example row keys:', sorted(next(iter(new.values())).keys()))
fo = {k for k, g in old.items() if g.get('status') == 'FAIL'}
fn = {k for k, g in new.items() if g.get('status') == 'FAIL'}
for name, keys in (('NEW FAIL', fn - fo), ('GONE FAIL', fo - fn)):
    c = collections.Counter(new.get(k, old.get(k)).get('id') or new.get(k, old.get(k)).get('gate') for k in keys)
    print(name, len(keys), dict(c.most_common(25)))
    for k in [k for k in sorted(keys) if len(sys.argv) < 4 or sys.argv[3] in k][:40]:
        g = new.get(k, old.get(k))
        print('   ', name[:4], g.get('gate'), g.get('clip'), g.get('lod'), g.get('region'), g.get('status'), round(g.get('worst') or 0, 2))
