#!/usr/bin/env python3
"""Gates for the Pit Lord body clips: soles per frame (lowest L/R foot-dominated vertex, the lower of the two is the
planted sole), jerk (world-rotation step per 1/48 s of head, hands, feet), stride (planted foot speed x cycle).
pl_probe.py <glb> [clip ...]"""
import json
import math
import sys

import numpy as np

from pl_common import glb_pose, idx

FEET = {s: (f'B_{s}_Foot', f'B_{s}_Toe0') for s in 'LR'}


def main():
    path = sys.argv[1]
    g = glb_pose.Glb(path)
    m = glb_pose.Model(g)
    ti = idx(g)
    joints = np.asarray(m.joints)
    prim = [p for p in m.primitives if p['skinned']][0]
    pi = m.primitives.index(prim)
    dom = joints[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(axis=1)]]
    sel = {s: np.isin(dom, [ti[n] for n in FEET[s]]) for s in 'LR'}
    clips = sys.argv[2:] or [a['name'] for a in g.json['animations'] if a['name'].startswith('PL_')]
    out = {}
    for c in clips:
        ts = m.clip_times(c)
        T = np.arange(ts[0], ts[-1] + 1e-6, 1 / 48)
        lows, Ws = [], []
        for t in T:
            W = m.world(m.sample(c, t))
            Ws.append(W)
            p = m.skinned_positions(W)[pi][0]
            lows.append([p[sel['L'], 1].min(), p[sel['R'], 1].min(), p[:, 1].min()])
        lows = np.array(lows)
        planted = lows[:, :2].min(axis=1)
        rec = {'len': round(ts[-1], 3), 'sole_min': round(float(planted.min()), 4),
               'sole_max': round(float(planted.max()), 4), 'body_low_end': round(float(lows[-1, 2]), 4)}
        # jerk: rotation step per frame and its change
        jr = {}
        for n in ('B_Head', 'B_L_Hand', 'B_R_Hand', 'B_L_Foot', 'B_R_Foot'):
            R = [W[ti[n], :3, :3] / np.linalg.norm(W[ti[n], :3, :3], axis=0) for W in Ws]
            st = [math.degrees(math.acos(np.clip((np.trace(R[i + 1] @ R[i].T) - 1) / 2, -1, 1)))
                  for i in range(len(R) - 1)]
            st = np.array(st)
            jr[n] = [round(float(st.max()), 1), round(float(np.abs(np.diff(st)).max()), 1) if len(st) > 1 else 0]
        rec['jerk_step_max_deg/d2'] = jr
        if c in ('PL_Walking', 'PL_Running'):
            # stride: the planted foot's backward speed while it is the lower foot, times the cycle
            pos = {s: np.array([W[ti[f'B_{s}_Foot'], :3, 3] for W in Ws]) for s in 'LR'}
            speeds = []
            for s, k in (('L', 0), ('R', 1)):
                v = np.gradient(pos[s][:, 2], 1 / 48)
                low = lows[:, k] <= lows[:, 1 - k]
                speeds.append(-np.median(v[low & (lows[:, k] < planted.min() + 0.02)]))
            rec['planted_speed'] = round(float(np.mean(speeds)), 4)
            rec['stride'] = round(float(np.mean(speeds) * ts[-1]), 4)
        out[c] = rec
        print(c, json.dumps(rec), flush=True)
    return out


if __name__ == '__main__':
    main()
