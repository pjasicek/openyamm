#!/usr/bin/env python3
"""C-08 Hatch Warden: a boss death of its own (orchestrator 2026-12-05: not Hesper's 8-degree tilt). The pod is torn
from its mast: a jolt (the shell lifts and twists, the barrels kick up), it wrenches off the top collar, topples on
its side over the base ring's edge with gravity's ease-in, drops the ring's height to the floor, bounces once and
settles, barrels drooping. The mast, the collar and the base ring (B_Root) stay hanging from the rail: the tear.
Death 1.3 s (C.md 6.6), Dead its last pose held 1 s. Edits the rig GLB in place (Death and Dead rebuilt).

    death.py <rig glb>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose  # noqa: E402

FPS = 30
LENGTH = 1.3
RING_TOP = 0.12           # the base ring's top: the shell's lower edge (model units)
HALF_WIDTH = 0.85         # the shell's half width at its foot
TILT = np.radians(90.0)   # on its side, falling toward -x (the eye and barrels stay toward the party)


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def keys(t):
    """(lift, twist, theta, drop, slide, barrel pitch) at time t."""
    lift = 0.05 * np.sin(np.pi * np.clip(t / 0.3, 0, 1))
    twist = np.radians(7.0) * np.sin(np.pi * np.clip(t / 0.35, 0, 1))
    if t < 0.15:
        theta = 0.0
    elif t < 0.35:
        theta = np.radians(10.0) * smooth((t - 0.15) / 0.2)
    elif t < 0.95:
        u = (t - 0.35) / 0.6
        theta = np.radians(10.0) + (TILT - np.radians(10.0)) * u * u      # gravity
    else:
        # one bounce up off the floor (a smaller angle never presses the shell under it), settling on its side
        theta = TILT - np.radians(7.0) * np.exp(-(t - 0.95) / 0.1) * abs(np.sin(np.pi * (t - 0.95) / 0.2))
    drop = RING_TOP * smooth((t - 0.7) / 0.3)
    slide = 0.12 * smooth((t - 0.6) / 0.45)
    if t < 0.2:
        pitch = np.radians(12.0) * np.sin(np.pi * t / 0.2)
    else:
        pitch = -np.radians(22.0) * smooth((t - 0.5) / 0.6)
    return lift, twist, theta, drop, slide, pitch


def rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def rot_y(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1.0, 0], [-s, 0, c]])


def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])


def quat(m):
    full = np.eye(4)
    full[:3, :3] = m
    return np.asarray(glb_pose.matrix_quaternion(full), np.float64)


def main():
    path = sys.argv[1]
    glb = glb_pose.Glb(path)
    nodes = glb.json['nodes']
    head = next(i for i, n in enumerate(nodes) if n.get('name') == 'B_Head')
    barrel = next(i for i, n in enumerate(nodes) if n.get('name') == 'B_Barrel')
    head_rest = np.array(nodes[head]['translation'])
    barrel_rest_q = np.array(nodes[barrel]['rotation'])
    barrel_rest = glb_pose.quaternion_matrix(barrel_rest_q)[:3, :3]
    pivot0 = np.array([-HALF_WIDTH, RING_TOP, 0.0])
    times = np.arange(0, round(LENGTH * FPS) + 1) / FPS
    head_t, head_q, barrel_q = [], [], []
    for t in times:
        lift, twist, theta, drop, slide, pitch = keys(t)
        rotation = rot_z(theta) @ rot_y(twist)
        pivot = pivot0 + [-slide, lift - drop, 0.0]
        head_t.append(pivot + rotation @ (head_rest - pivot0))
        head_q.append(quat(rotation))
        barrel_q.append(quat(barrel_rest @ rot_x(pitch)))
    head_q, barrel_q = np.array(head_q), np.array(barrel_q)
    for q in (head_q, barrel_q):
        for i in range(1, len(q)):
            if q[i] @ q[i - 1] < 0:
                q[i] = -q[i]

    def clip(name, ts, translation, head_rotation, barrel_rotation):
        animation = {'name': name, 'channels': [], 'samplers': []}
        time_accessor = glb.append_accessor(np.asarray(ts, np.float64)[:, None], 'SCALAR')
        for node, path_, values, kind in ((head, 'translation', translation, 'VEC3'),
                                          (head, 'rotation', head_rotation, 'VEC4'),
                                          (barrel, 'rotation', barrel_rotation, 'VEC4')):
            animation['samplers'].append({'input': time_accessor, 'output': glb.append_accessor(np.asarray(values), kind),
                                          'interpolation': 'LINEAR'})
            animation['channels'].append({'sampler': len(animation['samplers']) - 1,
                                          'target': {'node': node, 'path': path_}})
        return animation

    animations = [a for a in glb.json['animations'] if a['name'] not in ('Death', 'Dead')]
    animations.append(clip('Death', times, head_t, head_q, barrel_q))
    animations.append(clip('Dead', [0.0, 1.0], [head_t[-1]] * 2, [head_q[-1]] * 2, [barrel_q[-1]] * 2))
    glb.json['animations'] = animations
    glb.write(path)
    print('Death', LENGTH, 's,', len(times), 'keys; Dead held')


if __name__ == '__main__':
    main()
