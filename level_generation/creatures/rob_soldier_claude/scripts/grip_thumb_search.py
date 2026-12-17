#!/usr/bin/env python3
"""Search right-thumb offsets (grip_curl.py axes: Thumb1 flex and swing, Thumb2 and Thumb3 flex) on top of the finger
curl, judged on the spear and the glaive at Standing t=0 and Running t=0 (the two held thumb poses of the clip set):
thumb wrap round the shaft, distal gap, depth inside the shaft, angle round the axis from the fingers, and how close
the thumb comes to the index/middle fingers (min distance thumb vertex to finger vertex; < 0 is not measurable, so
also the count of thumb vertices within 3 mm of finger vertices as a proxy for the thumb sinking into a finger).
Usage: grip_thumb_search.py <uncorrected body glb> <spear glb> <glaive glb> <finger curl json> <out json>"""
import itertools
import json
import sys

import numpy as np

import grip_audit_lib as G
import grip_curl

body, spear, glaive, cj, out = sys.argv[1:6]
base = grip_curl.parse(json.load(open(cj)))
D = np.array([0.0, 0.0, -1.0])
rigs = {'spear': G.Rig(body, spear), 'glaive': G.Rig(body, glaive)}
FR = [('Standing', 0.0), ('Running', 0.0)]
frames = {}
for name, rig in rigs.items():
    rig.curl = dict(base)
    for clip, t in FR:
        o = G.metrics(rig, clip, t, D)
        frames[(name, clip)] = (o['_frame'], o['finger_mean_ang'])


def thumb_eval(rig, fr, fmean, clip, t):
    _, _, L = rig.pose(clip, t)
    u, c0, R, e1, e2 = fr['u'], fr['c0'], fr['R'], fr['e1'], fr['e2']
    P = L[np.searchsorted(rig.sub, rig.parts['Thumb'])] - c0
    pr = P - np.outer(P @ u, u)
    r = np.linalg.norm(pr, axis=1)
    near = (r - R) * 1000 <= G.CONTACT_MM
    wrap = G.circ_span(np.degrees(np.arctan2(pr[near] @ e2, pr[near] @ e1)))
    P3 = L[np.searchsorted(rig.sub, rig.parts['Thumb3'])] - c0
    pr3 = P3 - np.outer(P3 @ u, u)
    r3 = np.linalg.norm(pr3, axis=1)
    j = int(np.argmin(r3))
    ang = np.degrees(np.arctan2(pr3[j] @ e2, pr3[j] @ e1))
    opp = abs((ang - fmean + 180) % 360 - 180)
    Fv = L[np.searchsorted(rig.sub, np.concatenate([rig.parts['Index'], rig.parts['Middle']]))] - c0
    d = np.linalg.norm(P[:, None, :] - Fv[None, :, :], axis=2).min(1)
    return wrap, float((r3[j] - R) * 1000), float((R - r).max() * 1000), float(opp), int((d < 0.003).sum())


rows = []
spec = json.loads(sys.argv[6]) if len(sys.argv) > 6 else [[-30, 60, 10], [-40, 50, 10], [0, 60, 10], [0, 60, 10]]
grid = list(itertools.product(*(range(*s) for s in spec)))   # optional 6th arg: [[start, stop, step] x 4]
if (0, 0, 0, 0) not in grid:
    grid.append((0, 0, 0, 0))
print('combos', len(grid), flush=True)
for k, (f1, s1, f2, f3) in enumerate(grid):
    ang = dict(base)
    ang.update({('Thumb', 1, 'flex'): f1, ('Thumb', 1, 'swing'): s1, ('Thumb', 2, 'flex'): f2, ('Thumb', 3, 'flex'): f3})
    ev = []
    for name, rig in rigs.items():
        rig.curl = ang
        for clip, t in FR:
            fr, fmean = frames[(name, clip)]
            ev.append(thumb_eval(rig, fr, fmean, clip, t))
    rows.append({'a': [f1, s1, f2, f3], 'wrap': min(e[0] for e in ev), 'gap': max(e[1] for e in ev),
                 'pen': max(e[2] for e in ev), 'opp': min(e[3] for e in ev), 'touch_fingers': max(e[4] for e in ev),
                 'detail': [[e[0], round(e[1], 1), round(e[2], 1), round(e[3]), e[4]] for e in ev]})
    if k % 200 == 0:
        print(k, rows[-1], flush=True)
ok = [r for r in rows if r['wrap'] >= 100 and r['gap'] <= 2.0 and r['pen'] <= 3.5 and r['opp'] >= 90]
ok.sort(key=lambda r: (r['touch_fingers'], sum(abs(v) for v in r['a'])))
print('base', rows[grid.index((0, 0, 0, 0))])
print('candidates', len(ok))
for r in ok[:15]:
    print(r)
json.dump({'rows': rows, 'ok': ok[:50]}, open(out, 'w'), indent=0)
