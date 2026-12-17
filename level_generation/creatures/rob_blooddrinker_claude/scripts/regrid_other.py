"""From a tune_wings.py result list, writes a new candidate json with the no-hit candidates of one side and the other
side set to a given pose, to read that side's own lowest point.
Usage: regrid_other.py <grid json> <result txt> <side L|R> <other r,s,k,w> <out json>"""
import json
import sys

grid = json.load(open(sys.argv[1]))
side, other = sys.argv[3], [float(x) for x in sys.argv[4].split(',')]
keep = {}
for line in open(sys.argv[2]):
    parts = line.split()
    if len(parts) > 4 and parts[3] == 'hit_frames' and parts[4] == '0':
        c = grid[parts[0]]
        c['DEAD'][('R' if side == 'L' else 'L')] = other
        keep[parts[0]] = c
json.dump(keep, open(sys.argv[5], 'w'), indent=0)
print(len(keep), 'candidates ->', sys.argv[5])
