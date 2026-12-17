"""Copy of a reduction_uv_audit.py JSON with only the body material's (Rob_FE_*) faces listed, for
reduction_uv_closeups.py (the cage Fringe's tiled UVs otherwise fill every cluster). Usage: audit_body_only.py <in> <out>"""
import json
import sys

d = json.load(open(sys.argv[1]))
for levels in d['nodes'].values():
    for prims in levels:
        for p in prims:
            if not p['material'].startswith('Rob_FE'):
                p['faces_list'] = []; p['escaping'] = 0
json.dump(d, open(sys.argv[2], 'w'))
print('BODY ONLY', sys.argv[2])
