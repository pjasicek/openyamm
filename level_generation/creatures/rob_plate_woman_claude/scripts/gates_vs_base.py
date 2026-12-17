"""Shared gates on an R candidate against the same gates on its installed base (mesh, skin and clips unchanged): every
row keyed by asset, clip, LOD and gate; lists the rows whose result differs and the rows FAIL on both, by gate.
Usage: gates_vs_base.py <candidate gates.json> <base gates.json>"""
import collections
import json
import sys


def rows(path):
    d = json.load(open(path))
    out = {}
    for g in d['gates']:
        key = tuple(str(g.get(k)) for k in ('asset', 'clip', 'lod', 'gate', 'region'))
        out[key] = g
    return d, out


cd, cand = rows(sys.argv[1])
bd, base = rows(sys.argv[2])
print('candidate', cd['status'], cd['counts'])
print('base     ', bd['status'], bd['counts'])
diff, both = [], collections.Counter()
for k in sorted(set(cand) | set(base)):
    a, b = cand.get(k, {}).get('status'), base.get(k, {}).get('status')
    if a != b:
        diff.append((k, b, a, base.get(k, {}).get('worst'), cand.get(k, {}).get('worst')))
    elif a == 'FAIL':
        both[(k[0], k[3], k[4])] += 1
print('rows differing:', len(diff))
for k, b, a, wb, wa in diff[:40]:
    print('  ', ' | '.join(x for x in k if x != 'None'), f'base {b} ({wb}) -> candidate {a} ({wa})')
print('FAIL on both (asset, gate, region, name: rows):')
for k, n in both.most_common(30):
    print('  ', ' | '.join(x for x in k if x != 'None'), n)
