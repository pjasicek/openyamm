"""Compare two shared-gate runs (claude_shared/gates gates.json): rows that FAIL or are UNVERIFIED in the variant but
PASS in the base (new faults), and rows failing in both whose value got worse by over 10 % (worse inherited faults).
LOD rows are matched by clip, LOD kind+level (colour0, shadow1, ...), check name and region.
Usage: gates_diff.py <base gates.json> <variant gates.json>"""
import json, re, sys


def rows(path):
    d = json.load(open(path))
    out = {}
    for g in d['gates']:
        lod = re.sub(r'^.*/', '', str(g.get('lod', '')))
        key = (g.get('asset'), g.get('clip'), lod, g.get('name') or g.get('gate'), str(g.get('region', '')))
        out[key] = g
    return d, out


bd, base = rows(sys.argv[1])
vd, var = rows(sys.argv[2])
print('base', bd['counts'], 'variant', vd['counts'])
sample = next(iter(var.values()))
print('row fields', sorted(sample.keys()))
new, worse = [], []
for k, g in var.items():
    st = g.get('status')
    if st not in ('FAIL', 'UNVERIFIED'):
        continue
    b = base.get(k)
    if b is None or b.get('status') in ('PASS', 'INFO', 'N/A'):
        new.append((k, g, b))
    elif st == 'FAIL' and b.get('status') == 'FAIL':
        try:
            if abs(float(g.get('worst'))) > 1.1 * abs(float(b.get('worst'))) + 1e-9:
                worse.append((k, g, b))
        except (TypeError, ValueError):
            pass
print(f'NEW faults: {len(new)}')
for k, g, b in sorted(new, key=lambda x: str(x[0])):
    print('  ', k, g.get('status'), g.get('worst'), 'base:', None if b is None else (b.get('status'), b.get('worst')))
print(f'WORSE inherited faults (>10 %): {len(worse)}')
for k, g, b in sorted(worse, key=lambda x: str(x[0])):
    print('  ', k, g.get('worst'), 'base', b.get('worst'))
