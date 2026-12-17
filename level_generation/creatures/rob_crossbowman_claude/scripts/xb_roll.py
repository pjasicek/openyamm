#!/usr/bin/env python3
"""Crossbowman (lane L6b): roll the left support hand under the tiller.

support_hand_rob.py lays the left fist's handle line along the tiller but keeps the roll the clip's own hand had:
in Standing the palm stood on the near side with the wrist above the tiller, in Attack it came from below; the fingers
then lay flat under the stock or stood up beside it. This sets the roll in the tiller's frame instead: given a pass
of support_hand_rob.py (<sup glb>) on the clips before it (<pre glb>), per key of B_L_Hand in <pre glb> it reads the
wrist's direction from the tiller axis in the solved clip at that time (PHI: the angle in the tiller's cross-section
from the far side S towards up U) and turns the hand of <pre glb> about its handle line (fist.json
handle_hand_local.A) by the difference to TARGET, weighted by how close the solved hand is to the tiller (1 within
2 cm of its handle line, 0 from 6 cm). support_hand_rob.py run again on the output then locks the rolled hand.
Usage: xb_roll.py <pre glb> <sup glb> <fist.json> <out glb> [--target 215] [--clips Standing,...]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_glbio  # noqa: E402
import xb_retarget as xr  # noqa: E402

gp = xr.gp
pre_p, sup_p, fist_p, out_p = sys.argv[1:5]
TARGET = float(sys.argv[sys.argv.index('--target') + 1]) if '--target' in sys.argv else 215.0
CLIPS = (sys.argv[sys.argv.index('--clips') + 1] if '--clips' in sys.argv else
         'Standing,Walking,Running,Attack,Hit,Death,Dead').split(',')
cb = json.load(open(HERE / 'work' / 'l6b' / 'crossbow.json'))
A, U, S = (np.array(cb[k]) for k in ('tiller_axis', 'up', 'span'))
C0 = np.array(cb['tiller_c0'])
fist = json.load(open(fist_p))
Ah = np.array(fist['handle_hand_local']['A'])
Ch = np.array(fist['handle_hand_local']['C'])

glb = gp.Glb(pre_p)
pre = gp.Model(glb)
sup = gp.Model(gp.Glb(sup_p))
on = xr.names(pre)
hand, bow = on.index('B_L_Hand'), on.index('Bow')


def state(m, clip, t):
    w = m.world(m.sample(clip, t))
    inv = np.linalg.inv(w[bow])
    wr = (inv @ w[hand])[:3, 3] - C0
    line = (inv @ w[hand] @ np.r_[Ch, 1.0])[:3] - C0
    d_line = np.hypot(line @ U, line @ S)
    hdir = (inv[:3, :3] @ w[hand][:3, :3] @ Ah)
    return np.degrees(np.arctan2(wr @ U, wr @ S)), d_line, float(np.sign(hdir @ A))


report = {}
for anim in glb.json['animations']:
    clip = anim['name']
    if clip not in CLIPS:
        continue
    for ch in anim['channels']:
        if ch['target']['node'] != hand or ch['target']['path'] != 'rotation':
            continue
        smp = anim['samplers'][ch['sampler']]
        times = np.asarray(glb.accessor(smp['input']))[:, 0]
        R = np.asarray(glb.accessor(smp['output']), float).reshape(-1, 4)
        out, rolls = [], []
        prev = 0.0
        for t, q in zip(times, R):
            phi, dl, sgn = state(sup, clip, float(t))
            wgt = float(np.clip((0.06 - dl) / 0.04, 0, 1))
            delta = (TARGET - phi + 180) % 360 - 180
            # rotation about A by +a lowers phi by a (U turns towards S = A x U); about the hand's line: sign of its
            # direction along A
            ang = -sgn * delta * wgt
            ang = prev + ((ang - prev + 180) % 360 - 180)   # continuous
            prev = ang
            rolls.append(ang)
            out.append(xr.qmul(q, Rotation.from_rotvec(np.radians(ang) * Ah).as_quat()))
        out = np.array(out)
        for i in range(1, len(out)):
            if np.dot(out[i], out[i - 1]) < 0:
                out[i] = -out[i]
        smp['output'] = glb.append_accessor(out.astype(np.float32), 'VEC4')
        report[clip] = {'roll_deg_min': round(float(np.min(rolls)), 1), 'roll_deg_max': round(float(np.max(rolls)), 1)}
        print('ROLL', clip, report[clip])
xb_glbio.compact(glb)
glb.write(out_p)
print('ROLL written', out_p, 'target', TARGET)
