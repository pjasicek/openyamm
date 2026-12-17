"""Rows of one gate (worst over LODs) per clip and region from several gate runs side by side.
Usage: gate_rows.py <gate name> <gates.json> [<gates.json> ...]"""
import json
import sys

name = sys.argv[1]
runs = [json.load(open(p)) for p in sys.argv[2:]]
keys = {}
for k, d in enumerate(runs):
    for g in d['gates']:
        if (g.get('name') or g.get('gate')) != name:
            continue
        key = (g.get('clip'), str(g.get('region', '')))
        v = g.get('worst')
        if v is None:
            continue
        cur = keys.setdefault(key, [None] * len(runs))
        if cur[k] is None or v > cur[k][0]:
            cur[k] = (v, g.get('status'))
for key in sorted(keys):
    print(f'{key[0]:9s} {key[1]:6s}', '  '.join('-' if c is None else f'{c[0]:7.1f} {c[1]:5s}' for c in keys[key]))
