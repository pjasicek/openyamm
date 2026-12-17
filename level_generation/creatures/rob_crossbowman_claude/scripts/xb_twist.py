#!/usr/bin/env python3
"""Crossbowman (lane L6b): the left forearm twist bone after the support hand moved the hand.

xb_clips.py keys B_L_ForearmTwist as 0.6 of the hand's twist about the forearm axis (the hand's rest offset), on the
clip's own hand; support_hand_rob.py and xb_roll.py then turn the hand (up to 80 deg of roll) without touching the
twist bone, so the wrist skin wrung. This rekeys the twist bone from the final hand keys (0.6 of the hand's twist
from its rest pose) in the clips where the support hand holds. Usage: xb_twist.py <in glb> <out glb> [--side L]
[--clips Standing,Walking,Running,Attack,Hit,Death,Dead]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_glbio  # noqa: E402
import xb_retarget as xr  # noqa: E402

gp = xr.gp
src, dst = sys.argv[1:3]
side = sys.argv[sys.argv.index('--side') + 1] if '--side' in sys.argv else 'L'
CLIPS = (sys.argv[sys.argv.index('--clips') + 1] if '--clips' in sys.argv else
         'Standing,Walking,Running,Attack,Hit,Death,Dead').split(',')
glb = gp.Glb(src)
m = gp.Model(glb)
on = xr.names(m)
hd, tw = on.index(f'B_{side}_Hand'), on.index(f'B_{side}_ForearmTwist')
axis = np.asarray(m.rest[hd][0], float)
axis /= np.linalg.norm(axis)
for anim in glb.json['animations']:
    chans = {(c['target']['node'], c['target']['path']): c for c in anim['channels']}
    if (hd, 'rotation') not in chans or anim['name'] not in CLIPS:
        continue
    smp_h = anim['samplers'][chans[(hd, 'rotation')]['sampler']]
    th = np.asarray(glb.accessor(smp_h['input']))[:, 0]
    Rh = np.asarray(glb.accessor(smp_h['output']), float).reshape(-1, 4)
    rinv = np.asarray(m.rest[hd][1], float) * [-1, -1, -1, 1]
    tws = np.array([xr.qpow(xr.swing_twist(xr.qmul(rinv, q), axis), 0.6) for q in Rh])
    for i in range(1, len(tws)):
        if np.dot(tws[i], tws[i - 1]) < 0:
            tws[i] = -tws[i]
    if (tw, 'rotation') in chans:
        smp = anim['samplers'][chans[(tw, 'rotation')]['sampler']]
        smp['input'] = smp_h['input']
        smp['output'] = glb.append_accessor(tws.astype(np.float32), 'VEC4')
    else:
        anim['samplers'].append({'input': smp_h['input'], 'output': glb.append_accessor(tws.astype(np.float32), 'VEC4'),
                                 'interpolation': 'LINEAR'})
        anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': tw, 'path': 'rotation'}})
    ang = [2 * np.degrees(np.arccos(min(1.0, abs(q[3])))) for q in tws]
    print('TWIST', anim['name'], 'max', round(float(max(ang)), 1), 'deg')
xb_glbio.compact(glb)
glb.write(dst)
print('TWIST written', dst)
