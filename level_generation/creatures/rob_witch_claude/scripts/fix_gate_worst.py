#!/usr/bin/env python3
"""Per gate and clip, the worst value on LOD colour0 in two run_gates files (fix lane, 2026-12-12).
    fix_gate_worst.py <old gates.json> <new gates.json> <gate> [<gate> ...]"""
import json
import sys


def table(path, gates):
    out = {}
    for g in json.load(open(path))['gates']:
        if g.get('gate') in gates and str(g.get('lod', '')).endswith('colour0'):
            k = (g['gate'], g.get('clip'), g.get('region'))
            out[k] = (g.get('status'), g.get('worst'), g.get('time_s'))
    return out


gates = set(sys.argv[3:])
a, b = table(sys.argv[1], gates), table(sys.argv[2], gates)
for k in sorted(set(a) | set(b), key=str):
    o, n = a.get(k), b.get(k)
    if (o and o[0] == 'FAIL') or (n and n[0] == 'FAIL'):
        f = lambda r: '-' if r is None else f'{r[0]:4s} {r[1]:8.2f} @{r[2]:.2f}'  # noqa: E731
        print(f'{k[0]:26s} {str(k[1]):13s} {str(k[2])[:40]:40s} v_old {f(o)} | v_new {f(n)}')
