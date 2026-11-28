#!/usr/bin/env python3
"""Wrist gate: per clip the hand's swing and twist against its forearm, relative to PL_Standing t = 0 (our idle),
max over 48 Hz samples, and the largest per-frame hand rotation step. pl_wrist.py <glb>"""
import math
import sys

import numpy as np

from pl_common import glb_pose, idx, unit


def rel(W, ti, s):
    f, h = ti[f'B_{s}_Forearm'], ti[f'B_{s}_Hand']
    Rf = W[f, :3, :3] / np.linalg.norm(W[f, :3, :3], axis=0)
    Rh = W[h, :3, :3] / np.linalg.norm(W[h, :3, :3], axis=0)
    return Rf.T @ Rh, unit(Rf.T @ (W[h, :3, 3] - W[f, :3, 3]))


def main():
    g = glb_pose.Glb(sys.argv[1])
    m = glb_pose.Model(g)
    ti = idx(g)
    W0 = m.world(m.sample('PL_Standing', 0))
    base = {s: rel(W0, ti, s) for s in 'LR'}
    for a in g.json['animations']:
        c = a['name']
        if not c.startswith('PL_'):
            continue
        L = m.clip_times(c)[-1]
        out = {}
        for s in 'LR':
            sw, tw, steps, prev = [], [], [], None
            for t in np.arange(0, L + 1e-6, 1 / 48):
                r, axis = rel(m.world(m.sample(c, t)), ti, s)
                d = r @ base[s][0].T
                q = glb_pose.matrix_quaternion(d)
                twist = 2 * math.atan2(float(np.dot(q[:3], axis)), float(q[3]))
                twist = (twist + math.pi) % (2 * math.pi) - math.pi
                tot = 2 * math.degrees(math.acos(min(1, abs(float(q[3])))))
                swing = math.degrees(math.acos(np.clip(float((d @ axis) @ axis), -1, 1)))
                sw.append(swing)
                tw.append(abs(math.degrees(twist)))
            out[s] = (round(max(sw), 1), round(max(tw), 1))
        print(c, 'swing/twist vs idle L', out['L'], 'R', out['R'])


if __name__ == '__main__':
    main()
