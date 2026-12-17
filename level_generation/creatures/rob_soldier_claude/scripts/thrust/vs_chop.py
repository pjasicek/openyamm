"""AttackThrust against the installed chop, row by row: every gate/region the thrust fails, with the chop's (Attack)
worst value from the shared run on the same body and spear (review/gates/shared_a), and whether the thrust is worse.
Rows are matched on gate and region; a region the chop does not have is matched on gate alone (its worst over regions).
Usage: vs_chop.py <thrust gates.json> [<shared gates.json>]"""
import json
import sys

thr = json.load(open(sys.argv[1]))['gates']
ref = json.load(open(sys.argv[2] if len(sys.argv) > 2 else
                     '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/review/gates/shared_a/gates.json'))['gates']


def worst(rows):
    vals = [r['worst'] for r in rows if r.get('worst') is not None]
    if not vals:
        return None
    lower = rows[0].get('comparison') == '>='
    return min(vals) if lower else max(vals)


fails = {}
for r in thr:
    if r['clip'] == 'AttackThrust' and r['status'] == 'FAIL':
        fails.setdefault((r['asset'], r['gate'], r['region']), []).append(r)
worse = 0
for (asset, gate, region), rows in sorted(fails.items()):
    w = worst(rows)
    same = [r for r in ref if r['clip'] == 'Attack' and r['gate'] == gate and r['region'] == region]
    how = 'region'
    if not same:
        same = [r for r in ref if r['clip'] == 'Attack' and r['gate'] == gate]
        how = 'gate'
    c = worst(same) if same else None
    lower = rows[0].get('comparison') == '>='
    bad = c is None or (w < c if lower else w > c * 1.02 + 1e-9)
    worse += bad
    print(f"{'WORSE' if bad else 'ok   '} {gate:30s} {region:28s} thrust {w:10.2f} @ {rows[0]['time_s']:.3f}  "
          f"chop {('%.2f' % c) if c is not None else '-':>10s} ({how})")
print('rows worse than the chop:', worse)
