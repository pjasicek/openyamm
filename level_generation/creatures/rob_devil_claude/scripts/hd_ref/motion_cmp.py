#!/usr/bin/env python3
"""Motion audit summary against MM9 for the same body (motion_audit.py JSONs): per clip our amp_p90 / MM9's (motion
ratio), peak-speed ratio, and the worst region's bad share beyond our own Standing's (target: no region over 12 %
beyond Standing). Args: <ours json> <mm9 json>"""
import json, sys
A, B = (json.load(open(p))['clips'] for p in sys.argv[1:3])
std = {r: v['bad_pct'] for r, v in A['Standing']['deform'].items()}
worst_all = (None, -1)
for name, c in A.items():
    b = B.get(name)
    r = round(c['amp_p90'] / b['amp_p90'], 2) if b and b.get('amp_p90') else None
    s = round(c['peak_speed'] / b['peak_speed'], 2) if b and b.get('peak_speed') else None
    over = max(((rn, round(v['bad_pct'] - std.get(rn, 0), 1), v['bad_pct']) for rn, v in c['deform'].items()), key=lambda x: x[1])
    if name != 'Standing' and over[1] > worst_all[1]:
        worst_all = ((name,) + over, over[1])
    print('CLIP %-13s motion %-5s speed %-5s worst beyond Standing %s/%s%% (abs %s%%) hotspot %s %s%% loop_pop %s' % (
        name, r, s, over[0], over[1], over[2], c['hotspot']['joint'], c['hotspot']['bad_pct'], c.get('loop_pop')))
print('WORST', worst_all[0])
