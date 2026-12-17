"""One line of a rider_clips_solve.py CLIP report read from stdin: plan, blade error, gate rolls (max |upper|,
|forearm| and per frame). Usage: ... | python3 solve_summary.py"""
import json
import sys

line = [x for x in sys.stdin.read().splitlines() if x.startswith('CLIP')][-1]
d = json.loads(line[line.index('{'):])
r = d.get('gate_rolls_deg', [])
print('ERR max', max(d['blade_err_deg']), 'mean', round(sum(d['blade_err_deg']) / len(d['blade_err_deg']), 1))
if r:
    print('ROLLS max upper', max(abs(a) for a, b in r), 'forearm', max(abs(b) for a, b in r))
    print('ROLLS', r)
print('PLAN', d['attack_plan_deg'])
print('ERR', d['blade_err_deg'])
