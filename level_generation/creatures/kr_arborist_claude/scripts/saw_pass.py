#!/usr/bin/env python3
"""C-07 Arborist: the pole saw in the fall (run after floor_pass.py). In StaffDeath1 the staff set's pole would go 23
units under the floor and through the right thigh as the body lands. Per key of Death, the right hand turns about its
wrist by the smallest rotation (two axes across the pole up to 70 degrees, a roll about it) that keeps the saw 1 unit over
the floor and out of the body; searched key after key with a cost on the change from the last key and the angles low-passed, so the hand
never jerks (a key still failing after the low-pass is re-solved near its smoothed angles), and Dead holds Death's
last correction. Edits the GLB in place (the B_R_Hand rotation samplers of Death and Dead).

    saw_pass.py <rig glb> <saw glb>
"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / 'claude_shared/floor'))
sys.path.insert(0, str(HERE.parent))
import glb_pose  # noqa: E402
from saw_probe import POLE_BOTTOM, POLE_RADIUS, POLE_TOP, SKIP, saw_mesh, segment_distance  # noqa: E402

GAME = 320.0
GRID = np.radians(np.arange(-60, 61, 5))
CLEARANCE = 1.0 / GAME


def axis_angle(axis, angle):
    axis = axis / np.linalg.norm(axis)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def main():
    rig_path, saw_path = sys.argv[1], sys.argv[2]
    glb = glb_pose.Glb(rig_path)
    model = glb_pose.Model(glb)
    nodes = glb.json['nodes']
    node = {n.get('name'): i for i, n in enumerate(nodes)}
    names = [nodes[j]['name'] for j in model.joints]
    vertex_bone = np.array(names)[model.primitives[0]['joints'][:, 0]]
    check = ~np.isin(vertex_bone, SKIP)
    saw_p = saw_mesh(saw_path)[0]
    hand, forearm, socket = node['B_R_Hand'], node['B_R_Forearm'], node['Socket_Saw']
    socket_local = glb_pose.trs_matrix(*model.rest[socket])

    saw_h = np.c_[saw_p, np.ones(len(saw_p))]

    def frame(world):
        wrist, hand_world = world[hand][:3, 3], world[hand]
        pole = hand_world[:3, :3] @ socket_local[:3, :3] @ [0, 1, 0]
        across1 = np.cross(pole, [0.0, 1.0, 0.0])
        across1 = across1 / np.linalg.norm(across1) if np.linalg.norm(across1) > 1e-6 else np.array([1.0, 0, 0])
        return wrist, hand_world, (across1, np.cross(pole, across1), pole)

    def delta_of(axes, angles):
        return axis_angle(axes[1], angles[1]) @ axis_angle(axes[0], angles[0]) @ axis_angle(axes[2], angles[2])

    def score(world, body, angles):
        wrist, hand_world, axes = frame(world)
        delta = delta_of(axes, angles)
        moved = np.eye(4)
        moved[:3, :3] = delta
        moved[:3, 3] = wrist - delta @ wrist
        saw_world = moved @ hand_world @ socket_local
        low = (saw_h @ saw_world.T)[:, 1].min()
        top = (saw_world @ [0, POLE_TOP, 0, 1])[:3]
        bottom = (saw_world @ [0, POLE_BOTTOM, 0, 1])[:3]
        inside = int((segment_distance(body[check], bottom, top) < 1.5 * POLE_RADIUS).sum())
        return 1000 * max(0.0, CLEARANCE - low) * GAME + 3 * inside, low, inside, delta

    def search(world, body, centre, step, reach, previous):
        best = None
        offsets = np.radians(np.arange(-reach, reach + 1e-6, step))
        for a in offsets:
            for b in offsets:
                for c in offsets * 1.5:
                    angles = centre + np.array([a, b, c])
                    if np.abs(angles[:2]).max() > np.radians(70) or abs(angles[2]) > np.radians(180):
                        continue
                    penalty, low, inside, _ = score(world, body, angles)
                    cost = penalty + 0.6 * np.degrees(np.abs(angles[:2])).sum() + 0.2 * np.degrees(abs(angles[2])) \
                        + 1.5 * np.degrees(np.abs(angles - previous)).sum()
                    if best is None or cost < best[0]:
                        best = (cost, angles, low, inside)
        return best

    for clip in ('Death',):
        animation = glb.json['animations'][model.clips[clip]]
        channel = next(c for c in animation['channels'] if c['target']['node'] == hand and c['target']['path'] == 'rotation')
        sampler = animation['samplers'][channel['sampler']]
        keys = glb.accessor(sampler['input'])[:, 0]
        values = glb.accessor(sampler['output']).astype(np.float64)
        poses = []
        for time in keys:
            world = model.world(model.sample(clip, float(time)))
            poses.append((world, model.skinned_positions(world)[0][0]))
        # Greedy in time (coarse then fine around the choice), the angles low-passed, then any key still failing
        # re-solved locally around its smoothed angles.
        angles, previous = [], np.zeros(3)
        for world, body in poses:
            coarse = search(world, body, previous, 15, 60, previous)[1]
            previous = search(world, body, coarse, 5, 10, previous)[1]
            angles.append(previous)
        angles = gaussian_filter1d(np.array(angles), 1.0, axis=0, mode='nearest')
        for i, (world, body) in enumerate(poses):
            penalty, low, inside, _ = score(world, body, angles[i])
            if low < CLEARANCE or inside:
                for step, reach in ((8, 32), (3, 9)):
                    angles[i] = search(world, body, angles[i], step, reach, angles[i])[1]
        out = values.copy()
        worst = 0.0
        for i, (world, body) in enumerate(poses):
            _, low, inside, delta = score(world, body, angles[i])
            worst = min(worst, low * GAME)
            parent = world[forearm][:3, :3] / np.linalg.norm(world[forearm][:3, :3], axis=0)
            local = glb_pose.quaternion_matrix(values[i])[:3, :3]
            new = parent.T @ delta @ parent @ local
            out[i] = glb_pose.matrix_quaternion(np.vstack([np.c_[new, np.zeros(3)], [0, 0, 0, 1]]))
            if i and out[i] @ out[i - 1] < 0:
                out[i] = -out[i]
        last = out[-1]
        print(f'{clip}: largest turn {np.degrees(np.abs(angles)).max(0).round(0)} (across, across, roll), '
              f'lowest saw point {worst:.1f} units')
        sampler['output'] = glb.append_accessor(out.astype(np.float32), 'VEC4')
    dead = glb.json['animations'][model.clips['Dead']]
    channel = next(c for c in dead['channels'] if c['target']['node'] == hand and c['target']['path'] == 'rotation')
    sampler = dead['samplers'][channel['sampler']]
    count = len(glb.accessor(sampler['input']))
    sampler['output'] = glb.append_accessor(np.tile(last, (count, 1)).astype(np.float32), 'VEC4')
    glb.write(rig_path)


if __name__ == '__main__':
    main()
