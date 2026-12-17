#!/usr/bin/env python3
"""Crossbowman (lane L6b): the humanoid set's "2Hand Crossbow" clips on our rig, without Blender (glTF space).

World rule (as mm7_m154_claude/scripts/retarget.py, the base's own retarget): our rig's joints were built on frames
cloned from the set's (B_* names; bind rotations equal the set's turned 180 deg about +Y up to the A-pose swing, measured
by work/l6b/src_info.py: trunk 0-4 deg, arms 56-68 deg), so every shared joint takes the set's WORLD rotation turned by
T (180 deg about +Y; the set faces -Z in glTF, we face +Z), and its local rotation follows from the parent's world
rotation. Translations are ours (bone lengths), except B_Pelvis: the set's pelvis world position turned and scaled by
the pelvis-height ratio. Keys at the set's 30 fps.

Joints the set lacks: twist bones (B_*_ForearmTwist 0.6 of the hand's twist about the forearm axis, ramped as the
base's twist_bones.py; B_*_UpperArmTwist rest), Bow (set by xb_clips.py), Arrow, Socket_Arrow_Release, StringNock
(rest). Fingers: the set's world copy (xb_clips.py replaces them with the solved grips).

Module use: retarget(src_model, clip, ours_model) -> (times, {node index: (rotations (n, 4), translations (n, 3))}).
CLI (analysis): xb_retarget.py <clip> [...]: per clip, the left palm in the right hand's frame (mean, spread) and the
world up/forward in the right hand's frame, for placing the crossbow."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation' / 'creatures' / 'claude_shared' / 'floor'))
import glb_pose as gp  # noqa: E402

SET = REPO / 'anim_library' / 'humanoid_set' / '2Hand Crossbow.glb'
T = np.diag([-1.0, 1.0, -1.0])
FPS = 30.0


def names(model):
    return [n.get('name', '') for n in model.glb.json['nodes']]


def rot_of(m):
    r = m[:3, :3]
    return r / np.linalg.norm(r, axis=0, keepdims=True)


def swing_twist(q, axis):
    """Twist part of quaternion q (x, y, z, w) about a unit axis."""
    p = np.dot(q[:3], axis) * axis
    t = np.array([*p, q[3]])
    n = np.linalg.norm(t)
    return t / n if n > 1e-9 else np.array([0, 0, 0, 1.0])


def qpow(q, k):
    q = q if q[3] >= 0 else -q
    ang = 2 * np.arccos(np.clip(q[3], -1, 1))
    s = np.sin(ang / 2)
    if s < 1e-9:
        return np.array([0, 0, 0, 1.0])
    ax = q[:3] / s
    return np.array([*(ax * np.sin(k * ang / 2)), np.cos(k * ang / 2)])


def qmul(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def retarget(src, clip, ours):
    sn, on = names(src), names(ours)
    sidx = {n: i for i, n in enumerate(sn)}
    times_src = src.clip_times(clip)
    dur = times_src[-1] - times_src[0]
    n_out = int(round(dur * FPS))
    times = np.arange(n_out + 1) / FPS
    joints = set(ours.joints)
    pelvis_o = on.index('B_Pelvis')
    bind_o = {j: np.linalg.inv(ours.inverse_binds[k]) for k, j in enumerate(ours.joints)}
    bind_s = {j: np.linalg.inv(src.inverse_binds[k]) for k, j in enumerate(src.joints)}
    k_h = bind_o[pelvis_o][1, 3] / bind_s[sidx['B_Pelvis']][1, 3]
    keys = {j: ([], []) for j in joints}
    for t in times:
        sw = src.world(src.sample(clip, times_src[0] + t))
        world = {}
        for j in ours.order:
            if j not in joints and on[j] != 'Rig':
                continue
            par = ours.parent[j]
            pw = world.get(par, np.eye(4)) if par >= 0 else np.eye(4)
            tr, rq, sc = ours.rest[j]
            name = on[j]
            if name in sidx and sidx[name] in set(src.joints):
                R = T @ rot_of(sw[sidx[name]])
                if name == 'B_Pelvis':
                    pos = T @ sw[sidx[name]][:3, 3] * k_h
                    local_t = np.linalg.inv(pw) @ np.r_[pos, 1]
                    tr = local_t[:3]
                Rl = rot_of(pw).T @ R
                rq = gp.matrix_quaternion(Rl)
            m = gp.trs_matrix(tr, rq, sc)
            world[j] = pw @ m
            if j in joints:
                keys[j][0].append(np.asarray(rq, float))
                keys[j][1].append(np.asarray(tr, float))
        # twist bones: 0.6 of the hand's twist about the forearm axis
        for side in 'LR':
            fa, hd, tw = on.index(f'B_{side}_Forearm'), on.index(f'B_{side}_Hand'), on.index(f'B_{side}_ForearmTwist')
            qh = keys[hd][0][-1]
            axis = ours.rest[hd][0] / np.linalg.norm(ours.rest[hd][0])
            keys[tw][0][-1] = qpow(swing_twist(qh, axis), 0.6)
    out = {j: (np.array(r), np.array(tt)) for j, (r, tt) in keys.items()}
    for j, (r, _) in out.items():           # sign-continuous quaternions
        for i in range(1, len(r)):
            if np.dot(r[i], r[i - 1]) < 0:
                r[i] = -r[i]
    return times, out


def pose_world(ours, keys, i):
    local = {j: [keys[j][1][i], keys[j][0][i], ours.rest[j][2]] for j in keys}
    return ours.world(local)


def palm(world, on, side):
    h = world[on.index(f'B_{side}_Hand')][:3, 3]
    f2 = world[on.index(f'B_{side}_Finger2')][:3, 3]
    return h + 0.65 * (f2 - h)


if __name__ == '__main__':
    src = gp.Model(gp.Glb(SET))
    ours = gp.Model(gp.Glb(REPO / 'level_generation/creatures/rob_crossbowman_claude/export/rob_crossbowman.glb'))
    on = names(ours)
    rh = on.index('B_R_Hand')
    for clip in sys.argv[1:]:
        times, keys = retarget(src, clip, ours)
        rows = []
        for i in range(len(times)):
            w = pose_world(ours, keys, i)
            M = w[rh]
            Ri = rot_of(M).T
            lp = Ri @ (palm(w, on, 'L') - M[:3, 3])
            rp = Ri @ (palm(w, on, 'R') - M[:3, 3])
            up = Ri @ np.array([0, 1.0, 0])
            fwd = Ri @ np.array([0, 0, 1.0])
            dist = np.linalg.norm(palm(w, on, 'L') - palm(w, on, 'R'))
            rows.append(np.r_[lp, rp, up, fwd, dist, M[:3, 3]])
        rows = np.array(rows)
        print(f'{clip}: {len(times)} keys, {times[-1]:.3f} s')
        print('  L palm in R hand frame mean', rows[:, 0:3].mean(0).round(3), 'std', rows[:, 0:3].std(0).round(3))
        print('  R palm in R hand frame', rows[0, 3:6].round(3))
        print('  palm-palm dist min/mean/max', rows[:, 12].min().round(3), rows[:, 12].mean().round(3), rows[:, 12].max().round(3))
        print('  up in R frame mean', rows[:, 6:9].mean(0).round(2), ' fwd', rows[:, 9:12].mean(0).round(2))
        print('  R hand world first', rows[0, 13:16].round(3), 'pelvis y first', keys[on.index('B_Pelvis')][1][0].round(3))
        for i in range(0, len(times), max(1, len(times) // 8)):
            print(f'    t {times[i]:.2f} Lpalm {rows[i, 0:3].round(3)} dist {rows[i, 12]:.3f} up {rows[i, 6:9].round(2)} fwd {rows[i, 9:12].round(2)}')
