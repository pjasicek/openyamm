"""Rows of one gate metric in several gates.json files, side by side.
Usage: gates_rows.py <metric> <label>=<gates.json> ..."""
import json
import sys


def rows(node, out):
    if isinstance(node, dict):
        if node.get('metric') == sys.argv[1] or node.get('gate') == sys.argv[1]:
            out.append(node)
        for v in node.values():
            rows(v, out)
    elif isinstance(node, list):
        for v in node:
            rows(v, out)


table = {}
for spec in sys.argv[2:]:
    label, path = spec.split('=', 1)
    found = []
    rows(json.load(open(path)), found)
    for r in found:
        key = tuple(str(r.get(k, '')) for k in ('clip', 'lod', 'side', 'subject', 'prop'))
        table.setdefault(key, {})[label] = (r.get('status'), r.get('value'), r.get('frame', r.get('time')))
for key in sorted(table):
    print(' '.join(key), ' | '.join(f'{lab} {v}' for lab, v in table[key].items()))
