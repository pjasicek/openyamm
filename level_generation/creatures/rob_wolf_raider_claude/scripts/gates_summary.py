"""Summarise a run_gates gates.json: FAIL and UNVERIFIED rows grouped by gate name, LOD0 colour only, worst value per
clip. Usage: python3 gates_summary.py <gates.json> [lod filter, default colour0]"""
import json
import sys
from collections import defaultdict

d = json.load(open(sys.argv[1]))
flt = sys.argv[2] if len(sys.argv) > 2 else 'colour0'
rows = d.get('gates') or []
if not rows:
    print('KEYS', list(d.keys()))
    sys.exit()
print('ROWKEYS', list(rows[0].keys()))
agg = defaultdict(list)
for r in rows:
    st = r.get('status')
    if st not in ('FAIL', 'UNVERIFIED'):
        continue
    lod = str(r.get('lod', r.get('mesh', '')))
    if flt not in lod and lod not in ('', 'all'):
        continue
    agg[(st, r.get('gate') or r.get('name'), r.get('region', ''))].append(r)
for (st, g, reg), rs in sorted(agg.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
    clips = sorted({str(r.get('clip')) for r in rs})
    worst = [r.get('value', r.get('worst')) for r in rs]
    thr = rs[0].get('threshold')
    print(f'{st:10s} {g} [{reg}] n={len(rs)} thr={thr} clips={clips} values={worst[:6]}')
