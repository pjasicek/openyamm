"""Ease the Soldier's arm animation in world space while preserving contact.

Run via f1_round.sh. The first pass establishes the support hand placement.
This pass smooths the right wrist, transports the left hand with it during
contact, and fits the elbows to the resulting endpoints. The key times
are the original keys plus the subframes needed for the eased curves.
"""

from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from f1_pose import CLIP, Glb, fade, normalize, write_rotations

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/gates'))
import run_gates


def unit(x):
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def dot(a, b):
    return (a * b).sum(axis=1)


def transpose(m):
    return m.swapaxes(1, 2)


def apply(m, v):
    return np.einsum('tij,tj->ti', m, v)


def rotation(v):
    return Rotation.from_rotvec(v.copy()).as_matrix()


def swing(a, b):
    cross = np.cross(a, b)
    return rotation(unit(cross + 1e-14) * np.arccos(np.clip(dot(a, b), -1, 1))[:, None])


def perpendicular(u, v):
    return unit(v - dot(u, v)[:, None] * u)


def orientations(x):
    return Rotation.from_matrix(x.copy())


def blend(a, b, t):
    delta = orientations(b @ transpose(a)).as_rotvec()
    return rotation(delta * t[:, None]) @ a


def twist(u, a, b):
    x = perpendicular(u, a)
    y = perpendicular(u, b)
    return np.arctan2(dot(u, np.cross(x, y)), dot(x, y))


def smooth_clip(src, dest):
    rig = run_gates.Glb(src)
    glb = Glb(src)
    _, clip, _, end = next(row for row in rig.clips() if row[0] == CLIP)
    anim = next(a for a in glb.json['animations'] if a['name'] == CLIP)
    keys = np.concatenate([rig.accessor(s['input']).ravel() for s in clip['samplers']])
    times = np.unique(np.r_[keys, np.linspace(0, end, 300), .119, .692].astype(np.float32)).astype(float)
    world = rig.pose(clip, times)
    diff = times[None, :] - times[:, None]
    dt = np.gradient(times)
    free = [(0, .119), (.692, end)]

    def smooth(x, sigma):
        # Weight by duration to account for the uneven sample spacing.
        kernel = np.exp(-0.5 * (diff / sigma) ** 2) * dt
        kernel /= kernel.sum(axis=1, keepdims=True)
        return kernel @ x

    def point(j):
        return world[:, j, :3, 3]

    def matrix(j):
        return world[:, j, :3, :3]

    def joint(side, name):
        return rig.names['Bip01 ' + side + ' ' + name]

    def ease(duration):
        return fade(times / duration) * fade((end - times) / duration)

    def window(a, b, c, d):
        return fade((times - a) / (b - a)) * fade((d - times) / (d - c))

    def arc(track, start, stop, bias=False):
        mask = (times >= start) & (times <= stop)
        t = (times[mask] - start) / (stop - start)
        indices = [np.argmin(np.abs(times - k)) for k in (start, stop)]
        if bias:
            # Slow the hand just before it closes and just after it opens.
            amount = t + (.09 if start == 0 else -.44) * t * (1 - t)
            if start == 0:
                amount += .45 * t**4 * (1 - t)
        else:
            amount = t
        return mask, Slerp([0, 1], orientations(track[indices]))(amount).as_matrix()

    # Limit smoothing to the middle of the pose. A wider kernel moves the
    # peak of the animation away from the original impact event at 0.351 s.
    main = joint('R', 'Hand')
    active = window(.14, .28, .50, .66)
    path = point(main)
    right_pos = path + (smooth(path, .00725) - path) * active[:, None]
    right_quats = normalize(orientations(matrix(main)).as_quat())
    right_target = Rotation.from_quat(smooth(right_quats, .00725)).as_matrix()
    right_rot = blend(matrix(main), right_target, active)

    output = {}
    for side in 'RL':
        left = side == 'L'
        upper, fore, hand = [joint(side, k) for k in ('UpperArm', 'Forearm', 'Hand')]
        shoulder, elbow, wrist = [point(j) for j in (upper, fore, hand)]
        if left:
            delta = right_rot @ transpose(matrix(main))
            hand_rot = delta @ matrix(hand)
            target = right_pos + apply(delta, wrist - point(main))
            # The contact frame in Xbase coordinates is measured by support_hand_rob.py.
            # Roll the wrist around it at the two ends of the contact interval.
            socket = rig.names['Xbase']
            center = point(socket) + matrix(socket) @ np.array([.0055, .0015, .6954])
            pivot = right_pos + apply(delta, center - point(main))
            axis = unit(apply(delta, matrix(socket) @ np.array([-.1436, -.0067, .9896])))
            angle = -24 * window(.01, .1, .132, .215) - 26 * window(.565, .675, .71, .815)
            roll = rotation(axis * np.radians(angle[:, None]))
            hand_rot = roll @ hand_rot
            target += window(.105, .119, .692, .706)[:, None] * (pivot + apply(roll, target - pivot) - target)
            for start, stop in free:
                mask, values = arc(hand_rot, start, stop, bias=True)
                hand_rot[mask] = values
        else:
            target, hand_rot = right_pos, right_rot

        # Preserve arm lengths and guide the elbow with the smoothed bend plane.
        x, y = elbow - shoulder, wrist - elbow
        first = np.linalg.norm(x, axis=-1)
        second = np.linalg.norm(y, axis=-1)
        dist = np.linalg.norm(target - shoulder, axis=-1)
        direction = unit(target - shoulder)
        pole0 = perpendicular(unit(wrist - shoulder), x)
        pole = perpendicular(direction, smooth(pole0, .023 if left else .024))
        pole = perpendicular(direction, pole0 + (pole - pole0) * ease(.070)[:, None])
        along = (first**2 + dist**2 - second**2) / (2 * dist)
        across = np.sqrt(np.maximum(first**2 - along**2, 0))
        elbow = shoulder + along[:, None] * direction + across[:, None] * pole
        new_upper = unit(elbow - shoulder)
        new_fore = unit(target - elbow)
        upper_rot = swing(unit(x), new_upper) @ matrix(upper)
        fore_rot = swing(unit(y), new_fore) @ matrix(fore)

        # The rig's elbow hinge is local Y. Only rotate around each bone's axis
        # while correcting the hinge alignment and easing forearm roll.
        angle = twist(new_upper, upper_rot[:, :, 1], np.cross(new_upper, new_fore))
        offset = smooth(angle, .007) * ease(.065) * (1 if left else .75)
        upper_rot = rotation(new_upper * offset[:, None]) @ upper_rot
        fore_quats = normalize(orientations(fore_rot).as_quat())
        alt = Rotation.from_quat(smooth(fore_quats, .022 if left else .026)).as_matrix()
        alt = swing(apply(alt, apply(transpose(fore_rot), new_fore)), new_fore) @ alt
        fore_rot = blend(fore_rot, alt, ease(.06))

        if left:
            for track in [upper_rot, fore_rot]:
                for start, stop in free:
                    mask, values = arc(track, start, stop)
                    mix = np.full(sum(mask), 1. if start == 0 else .75)
                    track[mask] = blend(track[mask], values, mix)

        for j, parent, child in [(upper, matrix(rig.parents[upper]), upper_rot),
                                 (fore, upper_rot, fore_rot), (hand, fore_rot, hand_rot)]:
            output[j] = orientations(transpose(parent) @ child).as_quat()
        if left:
            for name in ['Index1', 'Middle1', 'Pinky1', 'Ring1']:
                j = joint(side, name)
                local = transpose(matrix(hand)) @ matrix(j)
                for start, stop in free:
                    mask, values = arc(local, start, stop)
                    local[mask] = values
                output[j] = orientations(local).as_quat()
    write_rotations(glb, anim, times.astype(np.float32), output)
    glb.write(dest)


if __name__ == '__main__':
    smooth_clip(*map(Path, sys.argv[1:]))

