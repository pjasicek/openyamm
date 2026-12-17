"""Summarise a shared-gates run: FAIL/UNVERIFIED counts by gate name and region, with the worst value and where it
is, and the spear's own rows apart. Usage: gates_summary.py <gates.json> [<other gates.json> to compare]"""
import collections
import json
import sys


def load(path):
    d = json.load(open(path))
    out = collections.defaultdict(list)
    for g in d['gates']:
        if g.get('status') in ('FAIL', 'UNVERIFIED'):
            key = (g.get('asset'), g.get('gate'), g.get('region'), g.get('status'))
            out[key].append(g)
    return d, out


d, a = load(sys.argv[1])
print(d['status'], d['counts'])
b = load(sys.argv[2])[1] if len(sys.argv) > 2 else None
for key in sorted(a, key=lambda k: tuple(str(x) for x in k)):
    rows = a[key]
    w = max(rows, key=lambda g: abs(g.get('worst') or 0) if isinstance(g.get('worst'), (int, float)) else 0)
    extra = f' | other run {len(b.get(key, []))}' if b is not None else ''
    print(f'{key[0]:16} {key[3]:10} {str(key[1]):34} {str(key[2]):22} n={len(rows):3} worst {w.get("worst")} '
          f'@{w.get("clip")}/{w.get("lod")} t={w.get("time_s")} thr {w.get("threshold")}{extra}')
