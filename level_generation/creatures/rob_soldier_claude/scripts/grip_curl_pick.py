#!/usr/bin/env python3
"""Pick the smallest curl per finger from curl_search.json under given limits.
Usage: grip_curl_pick.py <curl_search.json> <min wrap> <max gap mm> <max pen mm>"""
import json
import sys

res = json.load(open(sys.argv[1]))
wmin, gmax, pmax = (float(v) for v in sys.argv[2:5])
for f, d in res.items():
    b = d['base']
    ok = [r for r in d['all'] if r['wrap'] >= wmin and r['gap'] <= gmax and r['pen'] <= pmax]
    ok.sort(key=lambda r: (sum(r['a']), r['pen']))
    print(f, 'base', b['wrap'], round(b['gap'], 1), round(b['pen'], 1))
    for r in ok[:5]:
        print('   ', r['a'], 'wrap', r['wrap'], 'gap', round(r['gap'], 1), 'pen', round(r['pen'], 1), r['detail'])
