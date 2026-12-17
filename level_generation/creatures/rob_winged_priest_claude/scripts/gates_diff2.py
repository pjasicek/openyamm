"""gates_diff.py, with each new or worse row of a reduced level also set against the base's own LOD0 row (colour0)
for the same clip, check and region: a far row that is no worse than the base's LOD0 (+5 %) only repeats a fault of
the full-detail mesh (the LOD keeps LOD0's vertices there; the base's coarser LOD happened to pass) and is listed
apart as 'equals base LOD0'. Usage: gates_diff2.py <base gates.json> <variant gates.json>"""
import json, re, sys


def rows(path):
    d = json.load(open(path))
    out = {}
    for g in d['gates']:
        lod = re.sub(r'^.*/', '', str(g.get('lod', '')))
        out[(g.get('asset'), g.get('clip'), lod, g.get('name') or g.get('gate'), str(g.get('region', '')))] = g
    return d, out


def num(g):
    try:
        return abs(float(g.get('worst')))
    except (TypeError, ValueError):
        return None


bd, base = rows(sys.argv[1])
vd, var = rows(sys.argv[2])
print('base', bd['counts'], 'variant', vd['counts'])
groups = {'new': [], 'worse': [], 'equals base LOD0': []}
for k, g in var.items():
    st = g.get('status')
    if st not in ('FAIL', 'UNVERIFIED'):
        continue
    b = base.get(k)
    kind = None
    if b is None or b.get('status') in ('PASS', 'INFO', 'N/A'):
        kind = 'new'
    elif st == 'FAIL' and b.get('status') == 'FAIL' and num(g) is not None and num(b) is not None \
            and num(g) > 1.1 * num(b) + 1e-9:
        kind = 'worse'
    if kind is None:
        continue
    lod = k[2]
    if lod not in ('colour0', 'shadow0', 'static') and lod[-1].isdigit():
        b0 = base.get((k[0], k[1], 'colour0', k[3], k[4]))
        if b0 is not None and num(b0) is not None and num(g) is not None and num(g) <= 1.05 * num(b0) + 1e-9:
            groups['equals base LOD0'].append((k, g, b, b0))
            continue
    groups[kind].append((k, g, b, None))
for name, items in groups.items():
    print(f'{name.upper()}: {len(items)}')
    for k, g, b, b0 in sorted(items, key=lambda x: str(x[0])):
        print('  ', k, g.get('status'), round(num(g), 3) if num(g) is not None else None,
              'base:', None if b is None else (b.get('status'), round(num(b), 3) if num(b) is not None else None),
              '' if b0 is None else f'base LOD0: {b0.get("status")} {round(num(b0), 3)}')
