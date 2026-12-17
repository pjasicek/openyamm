"""Compare two run_gates.py results (2026-12-12, neck fix): FAIL rows by gate type (counts, worst), row types new in
the second run, and the head_penetration rows by clip. Args: <old gates.json> <new gates.json>"""
import json, sys
from collections import defaultdict


def load(p):
    d = json.load(open(p))
    fails = defaultdict(list)
    for g in d['gates']:
        if g.get('status') == 'FAIL':
            fails[g['gate']].append(g)
    return d, fails


(do, fo), (dn, fn) = load(sys.argv[1]), load(sys.argv[2])
print('COUNTS old', do['counts'], '\nCOUNTS new', dn['counts'])
for k in sorted(set(fo) | set(fn)):
    wo = max((r['worst'] for r in fo.get(k, [])), default=None, key=lambda x: abs(x) if isinstance(x, (int, float)) else 0)
    wn = max((r['worst'] for r in fn.get(k, [])), default=None, key=lambda x: abs(x) if isinstance(x, (int, float)) else 0)
    print('GATE %-30s old %4d (worst %s)  new %4d (worst %s)%s' % (k, len(fo.get(k, [])), wo, len(fn.get(k, [])), wn,
                                                                   '  NEW TYPE' if k not in fo else ''))
for name, f in (('old', fo), ('new', fn)):
    by = defaultdict(list)
    for r in f.get('head_penetration_mm', []):
        by[r['clip']].append((r['region'], r['worst']))
    for clip, rows in sorted(by.items()):
        print('HEADPEN', name, clip, len(rows), 'worst %.1f' % max(w for _, w in rows), sorted(set(rg for rg, _ in rows))[:6])
