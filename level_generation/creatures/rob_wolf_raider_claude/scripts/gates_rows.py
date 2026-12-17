"""Print FAIL rows of a run_gates gates.json for the given gate names (LOD0 colour or bone rows), with time and detail.
Usage: python3 gates_rows.py <gates.json> <gate> [<gate> ...]"""
import json
import sys

d = json.load(open(sys.argv[1]))
want = set(sys.argv[2:])
for r in d['gates']:
    if r['gate'] in want and r['status'] == 'FAIL' and ('colour0' in str(r['lod']) or r['lod'] in ('all', '', None)
                                                       or 'bone' in str(r['lod'])):
        det = json.dumps(r.get('detail'))[:300]
        print(r['clip'], r['gate'], r['region'], round(r['worst'], 3), 't', r['time_s'], r['lod'], det)
