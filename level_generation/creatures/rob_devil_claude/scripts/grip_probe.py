#!/usr/bin/env python3
"""Probe the right-hand grip of a devil GLB: per clip at t, which right finger joints have rotation channels and
whether they match fist.json; the Whip_Grip axis against the palm frame (palm normal side). Args: <glb> <fist json> [clip:t ...]"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); f = json.load(open(sys.argv[2]))
doc = m.glb.json; names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}
print('RIGHT HAND NODES', [n for n in names if n and n.startswith('Bip01 R') and any(k in n for k in ('Finger', 'Index', 'Middle', 'Ring', 'Pinky', 'Thumb'))])
print('GRIP NODES', [n for n in names if n and ('Whip_Grip' in n or n == 'Whip01')])
for item in sys.argv[3:] or ['Standing:0']:
    clip, t = item.split(':'); t = float(t)
    an = doc['animations'][m.clips[clip]]
    chn = {names[c['target']['node']] for c in an['channels'] if c['target']['path'] == 'rotation'}
    miss = [k for k in f['quats'] if k not in chn]
    loc = m.sample(clip, t); W = m.world(loc)
    dev = []
    for k, q in f['quats'].items():
        cur = loc.get(ix[k], m.rest[ix[k]])[1]
        dev.append((k, round(float(np.degrees(2 * np.arccos(min(1, abs(np.dot(cur, q)))))), 1)))
    H = W[ix['Bip01 R Hand']]
    g = W[ix['Whip_Grip']]
    gp = g[:3, 3]; ga = g[:3, :3] @ np.array([0, 1, 0.0])
    # palm normal now: rest palm_n carried by the hand
    W0 = m.world({}); R0 = W0[ix['Bip01 R Hand']][:3, :3]; Rt = H[:3, :3]
    pn = Rt @ R0.T @ np.array(f['palm_n']); ph = Rt @ R0.T @ np.array(f['palm_h'])
    wr = H[:3, 3]
    mc = np.mean([W[ix[f'Bip01 R {k}1']][:3, 3] for k in ('Index', 'Middle', 'Ring', 'Pinky')], 0)
    print(clip, t, 'missing channels', miss, 'max dev deg', max(d for _, d in dev))
    print('   grip start rel wrist: along hand', round(float((gp - wr) @ ph), 3), 'palm-normal side', round(float((gp - wr) @ pn), 3),
          '| knuckle centre palm-normal', round(float((mc - wr) @ pn), 3), 'grip axis . palm_n', round(float(ga @ pn), 2))
