"""Writes a tune_wings.py candidate grid for the Dead pose (raise x sweep x fold x wave).
Usage: dead_grid.py <out json> <raises> <sweeps> <folds> <waves> [<side L|R> <other side r,s,k,w>]
(each a comma list; with a side, only that side varies and the other keeps the given pose)"""
import itertools
import json
import sys

out = sys.argv[1]
axes = [[float(x) for x in a.split(',')] for a in sys.argv[2:6]]
side = sys.argv[6] if len(sys.argv) > 6 else None
other = [float(x) for x in sys.argv[7].split(",")] if side else None


def pose(p):
    if not side:
        return p
    return {side: p, ("R" if side == "L" else "L"): other}


cands = {f"{side or ''}r{r:g}s{s:g}k{k:g}w{w:g}": {"DEAD": pose([r, s, k, w])}
         for r, s, k, w in itertools.product(*axes)}
json.dump(cands, open(out, 'w'), indent=0)
print(len(cands), 'candidates ->', out)
