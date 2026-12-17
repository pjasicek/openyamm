#!/usr/bin/env python3
"""T -> R phase, lane B1: summary of a shared-gates run (review/gates/<dir>/shared/gates.json): FAIL and UNVERIFIED
counts per check name and clip, worst values, and (with a second gates.json) the same counts there, to tell new
failures from ones the earlier version already had.
Usage: t2r_gate_fails.py <gates.json> [<earlier gates.json>]"""
import json
import sys
from collections import Counter


def rows(path):
    d = json.load(open(path))
    out = []

    def walk(o):
        if isinstance(o, dict):
            if 'status' in o and ('gate' in o or 'check' in o or 'name' in o):
                out.append(o)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(d)
    return out


def summary(path):
    c = Counter()
    ex = {}
    for r in rows(path):
        if r['status'] in ('FAIL', 'UNVERIFIED'):
            name = r.get('gate') or r.get('check') or r.get('name')
            key = (r['status'], name, r.get('clip', ''))
            c[key] += 1
            ex.setdefault(key, {k: v for k, v in r.items() if k not in ('status',)})
    return c, ex


a, ex = summary(sys.argv[1])
b = summary(sys.argv[2])[0] if len(sys.argv) > 2 else None
names = Counter()
for (s, n, clip), k in a.items():
    names[(s, n)] += k
print('by check:')
for (s, n), k in names.most_common():
    prev = sum(v for (s2, n2, _), v in b.items() if (s2, n2) == (s, n)) if b is not None else ''
    print(f'  {s:10s} {n}: {k}' + (f'   earlier {prev}' if b is not None else ''))
print('by check and clip:')
for key, k in sorted(a.items(), key=lambda x: -x[1])[:40]:
    prev = b.get(key, 0) if b is not None else ''
    print(f'  {key[0]:10s} {key[1]} {key[2]}: {k}' + (f'   earlier {prev}' if b is not None else ''))
    e = json.dumps(ex[key])[:300]
    print('     e.g.', e)
