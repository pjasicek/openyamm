#!/usr/bin/env python3
"""Search finger curl offsets (grip_curl.py) per finger, judged on the spear and the glaive at Standing t=0 (the
held pose of every clip but Running/Jog) and Running t=0: the finger's wrap round the shaft, its distal gap and how
deep any of its skin sinks into the shaft. Fingers are searched one at a time (the others at 0).
Usage: grip_curl_search.py <body glb> <spear glb> <glaive glb> <out json>"""
import itertools
import json
import sys

import numpy as np

import grip_audit_lib as G

body, spear, glaive, out = sys.argv[1:5]
D = np.array([0.0, 0.0, -1.0])
rigs = {'spear': G.Rig(body, spear), 'glaive': G.Rig(body, glaive)}
FR = [('Standing', 0.0), ('Running', 0.0)]
frames = {}
for name, rig in rigs.items():
    for clip, t in FR:
        o = G.metrics(rig, clip, t, D)
        frames[(name, clip)] = o['_frame']


def finger_eval(rig, fr, clip, t, f):
    _, _, L = rig.pose(clip, t)
    u, c0, R, e1, e2 = fr['u'], fr['c0'], fr['R'], fr['e1'], fr['e2']
    ids = np.searchsorted(rig.sub, rig.parts[f])
    P = L[ids] - c0
    pr = P - np.outer(P @ u, u)
    r = np.linalg.norm(pr, axis=1)
    near = (r - R) * 1000 <= G.CONTACT_MM
    wrap = G.circ_span(np.degrees(np.arctan2(pr[near] @ e2, pr[near] @ e1)))
    d3 = np.searchsorted(rig.sub, rig.parts[f + '3'])
    P3 = L[d3] - c0
    r3 = np.linalg.norm(P3 - np.outer(P3 @ u, u), axis=1)
    # finger into the palm or the neighbour fingers is not measured here; the sheet shows it
    return wrap, float((r3 - R).min() * 1000), float((R - r).max() * 1000)


res = {}
grid = list(itertools.product((0, 10, 20), range(0, 70, 10), range(0, 70, 10)))
for f in G.FINGERS:
    rows = []
    for a1, a2, a3 in grid:
        ang = {(f, 1): a1, (f, 2): a2, (f, 3): a3}
        ev = []
        for name, rig in rigs.items():
            rig.curl = ang
            for clip, t in FR:
                ev.append(finger_eval(rig, frames[(name, clip)], clip, t, f))
            rig.curl = None
        wrap = min(e[0] for e in ev)
        gap = max(e[1] for e in ev)
        pen = max(e[2] for e in ev)
        rows.append({'a': [a1, a2, a3], 'wrap': wrap, 'gap': gap, 'pen': pen,
                     'detail': [[e[0], round(e[1], 1), round(e[2], 1)] for e in ev]})
    base = rows[0]
    good = [r for r in rows if r['wrap'] >= 200 and r['gap'] <= 3.0]
    good.sort(key=lambda r: (round(r['pen']), sum(r['a'])))
    res[f] = {'base': base, 'best': good[:8], 'all': rows}
    print(f, 'base', base['a'], base['wrap'], round(base['gap'], 1), round(base['pen'], 1), flush=True)
    for r in good[:8]:
        print('   ', r['a'], 'wrap', r['wrap'], 'gap', round(r['gap'], 1), 'pen', round(r['pen'], 1), r['detail'], flush=True)
json.dump(res, open(out, 'w'), indent=0)
