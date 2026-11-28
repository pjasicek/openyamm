"""Fit the four strokes in MM9's Dragonfly flight phrase to the Ashkite's jointed wings.

Usage: python3 fit_flight.py <unmodified Hesper body.glb> <output.glb>
"""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.signal import find_peaks
from scipy.spatial.transform import Rotation

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES/'claude_shared/floor'))
from glb_pose import Glb, Model

DONOR = CREATURES/'mm9_dfly_claude/source/tier1/dragonfly1.glb'
# Measured in the source rest pose. Negative Z is towards the dragonfly's tail.
WINGS = {'Front_L': ('XwingA03', 'XwingAend03'), 'Front_R': ('XwingA', 'XwingAend'),
         'Rear_L': ('XwingA02', 'XwingAend02'), 'Rear_R': ('XwingA01', 'XwingAend01')}


def indices(model):
    return {node.get('name'): i for i, node in enumerate(model.glb.json['nodes'])}


def angles(vector):
    x, y, z = vector
    return np.array([np.arctan2(y, np.hypot(x, z)), np.arctan2(z, abs(x))])


def swing(a, b):
    cross = np.cross(a, b)
    q = np.append(cross, 1 + a @ b)
    return Rotation.from_quat(q / np.linalg.norm(q))


def fit(model, donor, clip_name, source_name):
    old = model.glb.json['animations'][model.clips[clip_name]]
    channels = [(c['target']['node'], c['target']['path']) for c in old['channels']]
    target, native = indices(model), indices(donor)
    roots = {target[name+'_Upper']: (target[name+'_Fore'], native[a], native[b]) for name, (a, b) in WINGS.items()}
    rest, native_rest = model.world({}), donor.world({})
    period, source_duration = model.clip_times(clip_name)[-1], donor.clip_times(source_name)[-1]
    assert period < 1, 'Start from the Hesper body before fitting the four-stroke phrase'
    duration = 4 * period
    times = np.linspace(0, duration, round(duration*48) + 1)
    curves = {key: [] for key in channels}
    assert all((root, 'rotation') in curves for root in roots)
    native_angles = []
    for t in times:
        world = donor.world(donor.sample(source_name, t/duration*source_duration))
        native_angles.append([angles(world[b, :3, 3]-world[a, :3, 3]) for _, a, b in roots.values()])
    native_angles = np.array(native_angles)
    # StandAir ends a few degrees off its first pose. Spread the correction through its last recovery.
    blend = np.clip((times/duration - .84)/.16, 0, 1)
    native_angles += (native_angles[0]-native_angles[-1]) * (blend*blend*(3-2*blend))[:, None, None]
    for frame, t in enumerate(times):
        phase = (t / period) % 1 if frame + 1 < len(times) else 0
        pose = model.sample(clip_name, phase*period)
        world = model.world(pose)
        for j, (root, (fore, a, b)) in enumerate(roots.items()):
            old_dir = world[fore, :3, 3] - world[root, :3, 3]
            old_dir /= np.linalg.norm(old_dir)
            rest_dir = rest[fore, :3, 3] - rest[root, :3, 3]
            elev, yaw = native_angles[frame, j]
            # Keep the Ashkite's wing sweep in plan and fit the donor's fore/aft feathering around it.
            yaw = angles(rest_dir)[1] + .8 * (yaw - angles(native_rest[b,:3,3]-native_rest[a,:3,3])[1])
            # The Ashkite has long jointed tips. Lift the stroke plane to clear its landing pad.
            elev = .85 * elev + np.deg2rad(19)
            desired = [np.sign(rest_dir[0])*np.cos(elev)*np.cos(yaw), np.sin(elev), np.cos(elev)*np.sin(yaw)]
            parent = Rotation.from_matrix(world[model.parent[root], :3, :3])
            pose[root][1] = (parent.inv()*swing(old_dir, desired)*parent*Rotation.from_quat(pose[root][1])).as_quat()
        for (node, path), values in curves.items():
            value = pose.get(node, model.rest[node])[('translation', 'rotation', 'scale').index(path)]
            if path == 'rotation' and values and value @ values[-1] < 0:
                value = -value
            values.append(value)
    clock = model.glb.append_accessor(times, 'SCALAR')
    result = {'name': clip_name, 'samplers': [], 'channels': []}
    for (node, path), values in curves.items():
        assert np.allclose(values[0], values[-1], atol=2e-4) or (
            path=='rotation' and np.allclose(values[0], -values[-1], atol=2e-4)), (node, path)
        data = model.glb.append_accessor(values, 'VEC4' if path=='rotation' else 'VEC3')
        result['channels'].append({'target': {'node': node, 'path': path}, 'sampler': len(result['samplers'])})
        result['samplers'].append({'input': clock, 'output': data, 'interpolation': 'LINEAR'})
    return result


def check_flight(model, clip):
    nodes = indices(model)
    elevations = []
    for t in model.clip_times(clip):
        world = model.world(model.sample(clip, t))
        wing = world[nodes['Front_L_Fore'], :3, 3] - world[nodes['Front_L_Upper'], :3, 3]
        elevations.append(np.degrees(angles(wing)[0]))
        assert min(points[:, 1].min() for points, _ in model.skinned_positions(world)) >= -.003, (clip, t)
    strokes, _ = find_peaks(-np.asarray(elevations), prominence=12)
    assert len(strokes) == 4, (clip, len(strokes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('body', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    model, donor = Model(Glb(args.body)), Model(Glb(DONOR))
    for clip, source in [('Fly', 'StandAir'), ('Run', 'Flap')]:
        model.glb.json['animations'][model.clips[clip]] = fit(model, donor, clip, source)
    result = Model(model.glb)
    for clip in ('Fly', 'Run'):
        check_flight(result, clip)
    model.glb.write(args.out)


if __name__ == '__main__':
    main()
