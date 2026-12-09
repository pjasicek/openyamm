"""The Cradle arm's kinematics (pure Python, shared by build_arm.py in Blender and arm_clips.py).

Two rigid segments on the base column at the rim (behind and to the right, 50 degrees): the upper arm (shoulder at B)
and the forearm (elbow at the upper arm's end). Each points along a yaw/pitch direction (no roll). The rest pose is
`folded` (standing upright along the rim like a resting crane, the forearm folded back down: intended view
first_v6); `water` raises the arm in an arch over the
bed with the nozzle above the sapling. Blender axes, map units (glTF: x, z, -y)."""
import math

import numpy as np

R_OUT, R_IN, H_RIM, H_SOIL = 280.0, 236.0, 112.0, 92.0
A0 = math.radians(50)
B = np.array([(R_IN + R_OUT) / 2 * math.cos(A0), (R_IN + R_OUT) / 2 * math.sin(A0), H_RIM + 62.0])
LU, LF = 150.0, 132.0
FOLDED = {'yaw_u': 140.0, 'pitch_u': 62.0, 'yaw_f': 320.0, 'pitch_f': -58.0}
WATER = {'yaw_u': 230.0, 'pitch_u': 70.0, 'yaw_f': 230.0, 'pitch_f': -25.0}


def rot(yaw, pitch):
    """Rotation taking +X to the direction (yaw about Z from +X, pitch up), no roll."""
    y, p = math.radians(yaw), math.radians(pitch)
    rz = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
    ry = np.array([[math.cos(p), 0, -math.sin(p)], [0, 1, 0], [math.sin(p), 0, math.cos(p)]])
    return rz @ ry


def joints(pose):
    e = B + rot(pose['yaw_u'], pose['pitch_u']) @ np.array([LU, 0, 0])
    t = e + rot(pose['yaw_f'], pose['pitch_f']) @ np.array([LF, 0, 0])
    return e, t


def transforms(pose):
    """4x4 rigid transforms (Blender axes) of the upper arm and the forearm from the rest (folded) pose to `pose`."""
    e0, _ = joints(FOLDED)
    e, _ = joints(pose)
    ru = rot(pose['yaw_u'], pose['pitch_u']) @ rot(FOLDED['yaw_u'], FOLDED['pitch_u']).T
    rf = rot(pose['yaw_f'], pose['pitch_f']) @ rot(FOLDED['yaw_f'], FOLDED['pitch_f']).T
    mu = np.eye(4)
    mu[:3, :3] = ru
    mu[:3, 3] = B - ru @ B
    mf = np.eye(4)
    mf[:3, :3] = rf
    mf[:3, 3] = e - rf @ e0
    return mu, mf


def blend(a, b, s):
    return {k: a[k] + (b[k] - a[k]) * s for k in a}


def clip_poses(name, fps=30):
    """(times, poses): `fold` 1.5 s from water to folded (eased); `water` 2.4 s, a loop holding the water pose with a
    small nod (the nozzle moves a few units, so a row's stream stays under it)."""
    if name == 'fold':
        n = round(1.5 * fps)
        out = []
        for k in range(n + 1):
            s = k / n
            s = s * s * (3 - 2 * s)
            out.append((k / fps, blend(WATER, FOLDED, s)))
        return out
    n = round(2.4 * fps)
    out = []
    for k in range(n + 1):
        ph = 2 * math.pi * k / n
        pose = dict(WATER)
        pose['pitch_u'] += 1.0 * math.sin(ph)
        pose['pitch_f'] += 2.5 * math.sin(ph - 0.6)
        out.append((k / fps, pose))
    return out
