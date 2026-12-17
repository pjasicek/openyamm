#!/usr/bin/env python3
"""Summaries of thumb_search.json: best wrap under pen/gap limits, Pareto rows.
Usage: grip_thumb_pick.py <thumb_search.json> [max pen] [max gap] [min opp]"""
import json
import sys

rows = json.load(open(sys.argv[1]))['rows']
pmax = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
gmax = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
omin = float(sys.argv[4]) if len(sys.argv) > 4 else 90.0
print('max wrap overall', max(r['wrap'] for r in rows))
for w in (60, 70, 80, 90, 100, 120):
    c = [r for r in rows if r['wrap'] >= w and r['opp'] >= omin]
    if c:
        b = min(c, key=lambda r: (max(r['pen'] - pmax, 0) + max(r['gap'] - gmax, 0), r['pen']))
        print(f'wrap>={w}: n {len(c)} best', b['a'], 'wrap', b['wrap'], 'gap', round(b['gap'], 1), 'pen', round(b['pen'], 1),
              'opp', round(b['opp']), 'touch', b['touch_fingers'], b['detail'])
ok = [r for r in rows if r['pen'] <= pmax and r['gap'] <= gmax and r['opp'] >= omin]
ok.sort(key=lambda r: -r['wrap'])
print('under pen/gap/opp limits:', len(ok))
for r in ok[:12]:
    print(r['a'], 'wrap', r['wrap'], 'gap', round(r['gap'], 1), 'pen', round(r['pen'], 1), 'opp', round(r['opp']),
          'touch', r['touch_fingers'], r['detail'])
