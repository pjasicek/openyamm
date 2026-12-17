"""Prints the gate rows of a run_gates gates.json that match a clip, LOD label, gate and region (any may be '*').
Usage: gate_row.py <gates.json> <clip> <lod> <gate> <region>"""
import json, sys

d = json.load(open(sys.argv[1]))
rows = d['gates']
want = sys.argv[2:6]
for r in rows:
    vals = [r.get('clip'), str(r.get('lod', '')).rsplit('/', 1)[-1], r.get('name') or r.get('gate'), r.get('region', '')]
    if all(w == '*' or w == str(v) for w, v in zip(want, vals)):
        print({k: r[k] for k in r if k in ('clip', 'lod', 'gate', 'region', 'status', 'value', 'worst', 'limit',
                                             'time_s', 'detail')})
