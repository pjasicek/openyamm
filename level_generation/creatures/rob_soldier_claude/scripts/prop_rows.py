"""Prop rows of two shared-gate runs side by side (a new prop against the one it replaces): per clip and gate, the
worst value of every row whose asset or region names the prop, and FAIL counts.
Usage: prop_rows.py <new gates.json> <old gates.json>"""
import json
import sys


def rows(path):
    out = {}
    for r in json.load(open(path))['gates']:
        if r['asset'] == 'body' and not any(k in r['region'] for k in ('halberd', 'glaive', 'spear')):
            continue
        key = (r['clip'], r['gate'], 'R' if r['region'].startswith('R ') else r['region'].split(' ')[0])
        cur = out.get(key)
        w = r.get('worst')
        if w is None:
            continue
        if cur is None or w > cur[0]:
            out[key] = (w, r['status'])
    return out


new, old = rows(sys.argv[1]), rows(sys.argv[2])
newk = {(c, g) for c, g, _ in new}
oldk = {(c, g) for c, g, _ in old}
worse = 0
for c, g in sorted(newk | oldk):
    nv = max((v for (cc, gg, _), v in new.items() if (cc, gg) == (c, g)), default=None)
    ov = max((v for (cc, gg, _), v in old.items() if (cc, gg) == (c, g)), default=None)
    flag = ''
    if nv and nv[1] == 'FAIL' and (ov is None or nv[0] > ov[0] * 1.02 + 1e-6):
        flag = 'WORSE'; worse += 1
    fmt = lambda v: '-' if v is None else f'{v[0]:9.2f} {v[1]}'
    print(f'{flag:5s} {c:10s} {g:28s} new {fmt(nv):>16s}   old {fmt(ov):>16s}')
print('prop rows worse than the old prop:', worse)
