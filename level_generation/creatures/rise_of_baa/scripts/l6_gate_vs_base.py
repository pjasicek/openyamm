#!/usr/bin/env python3
"""Lane L6: an R family's shared-gate run against its base's run (same gates.json config; an R keeps the base's
mesh, skin and clips, so it may fail only the rows the base fails, by about as much). Prints the rows that FAIL in the
R run and either PASS in the base run or are worse by more than 5 % (and 0.2 absolute), and a count summary.
Usage: l6_gate_vs_base.py <R gates.json> <base gates.json>"""
import json
import sys


def rows(path):
    out = {}
    for r in json.load(open(path))['gates']:
        key = (r.get('asset'), r.get('clip'), r.get('lod'), r.get('gate'), r.get('region'))
        out[key] = (r.get('status'), r.get('worst'))
    return out


new, old = rows(sys.argv[1]), rows(sys.argv[2])
fails = [k for k, (s, _) in new.items() if s == 'FAIL']
worse = []
for k in fails:
    ns, nv = new[k]
    os_, ov = old.get(k, (None, None))
    if os_ != 'FAIL':
        worse.append((k, nv, os_, ov))
    elif isinstance(nv, (int, float)) and isinstance(ov, (int, float)) and nv > ov * 1.05 and nv - ov > 0.2:
        worse.append((k, nv, os_, ov))
print(f'R fails {len(fails)}, base fails {sum(1 for s, _ in old.values() if s == "FAIL")}, '
      f'R fails not matched by the base: {len(worse)}')
for k, nv, os_, ov in worse[:60]:
    print('  ', ' | '.join(str(x) for x in k), f'R {nv} base {os_} {ov}')
