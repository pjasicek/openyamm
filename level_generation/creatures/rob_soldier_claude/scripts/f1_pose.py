"""Author the Soldier's two-hand animation using the existing skeleton.

The torso brings the left shoulder forward during the support phase. Keep the
head facing forwards and preserve the original right wrist orientation. After
the hand solve, swivel the elbow around the shoulder-wrist axis, ease the free
arm in and out, and adjust the finger curls in their local joint frames.
All edits are rotations. Run via scripts/f1_round.sh.
"""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS.parents[1] / 'claude_shared/floor'))
from glb_pose import Glb, Model, matrix_quaternion

CLIP = 'AttackThrust'


def fade(t):
    x = np.clip(t, 0, 1)
    return x * x * (3 - 2 * x)


def rotate(angle, axis='y'):
    return Rotation.from_euler(axis, angle, degrees=True).as_matrix()


def normalize(quats):
    q = np.asarray(quats, float)
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0:
            q[i] *= -1
    return q.astype(np.float32)


def write_rotations(glb, anim, times, rotations):
    key_times = glb.append_accessor(times.reshape(-1, 1), 'SCALAR')
    for j, quats in rotations.items():
        channel = next(ch for ch in anim['channels'] if ch['target'] == {'node': j, 'path': 'rotation'})
        sampler = anim['samplers'][channel['sampler']]
        sampler.update(input=key_times, output=glb.append_accessor(normalize(quats), 'VEC4'))


def turn(glb, model, anim, ids):
    nodes = [ids['Bip01 ' + name] for name in ['Spine', 'Spine1', 'Spine2', 'Head',
                                                'L Clavicle', 'L UpperArm', 'R UpperArm', 'R Hand']]
    quats = {j: [] for j in nodes}
    keys = model.clip_times(CLIP)
    times = np.unique(np.r_[keys, np.linspace(0, keys[-1], 183)].astype(np.float32))
    for t in times:
        pose = model.sample(CLIP, float(t))
        base = model.world(pose)
        ramp = fade((t - .015) / .13) * fade((.80 - t) / .125)
        reach = fade((t - .245) / .127) * fade((.61 - t) / .10)
        yaw = -ramp * (15 + reach * 27)

        def aim(j, rotation):
            parent = model.world(pose)[model.parent[j]][:3, :3]
            local = np.linalg.solve(parent, rotation @ base[j][:3, :3])
            pose[j] = [pose[j][0], matrix_quaternion(local), pose[j][2]]

        for j, twist, tilt in zip(nodes[:3], [.25, .62, 1], [1, 1, .6]):
            aim(j, rotate(yaw * twist) @ rotate(-2 * ramp * reach * tilt, 'x'))
        aim(nodes[3], np.eye(3))
        aim(nodes[4], rotate(yaw - 15 * ramp))
        aim(nodes[5], rotate(yaw * .1))
        aim(nodes[6], np.eye(3))
        aim(nodes[7], np.eye(3))
        for j in nodes:
            quats[j].append(pose[j][1])
    write_rotations(glb, anim, times, quats)


def swivel(glb, model, anim, ids):
    upper, fore, hand = [ids['Bip01 L ' + name] for name in ['UpperArm', 'Forearm', 'Hand']]
    times = np.unique(np.asarray(model.clip_times(CLIP), np.float32))
    angles = np.interp(times, [0, .035, .080, .115, .16, .25, .32, .38, .48, .56, .64, .68, .725, .75, .80],
                      [0, 0, 71, 77, 70, 53, 49, 26, 26, 54, 60, 72, 65, 35, 0]) * (74 / 68)
    quats = {upper: [], hand: []}
    for t, angle in zip(times, angles):
        world = model.world(model.sample(CLIP, float(t)))
        axis = world[hand][:3, 3] - world[upper][:3, 3]
        rotation = Rotation.from_rotvec(axis / np.linalg.norm(axis) * angle, degrees=True).as_matrix()
        parent = world[model.parent[upper]][:3, :3]
        quats[upper].append(matrix_quaternion(np.linalg.solve(parent, rotation @ world[upper][:3, :3])))
        quats[hand].append(matrix_quaternion(np.linalg.solve(rotation @ world[fore][:3, :3], world[hand][:3, :3])))
    write_rotations(glb, anim, times, quats)


def ease_free_arm(ts, q):
    # Interpolate through the rest poses without changing the solved contact keys.
    original = Slerp(ts, Rotation.from_quat(q))
    for start, end, mid in [(ts[0], .119, .039), (.692, ts[-1], .766)]:
        use = (ts >= start) & (ts <= end)
        t = (ts[use] - start) / (end - start)
        ease = .35 * fade(t) + .65 * t
        direct = Slerp([0, 1], original([start, end]))(ease)
        knot = Slerp([0, .42 if start == 0 else .58, 1], original([start, mid, end]))(ease)
        turn = Rotation.from_rotvec((knot * direct.inv()).as_rotvec() * .25)
        q[use] = (turn * direct).as_quat()
    return q


def finish(glb, model, thrust, ids):
    swivel(glb, model, thrust, ids)
    flex = json.loads((SCRIPTS / 'f1_flex.json').read_text())
    for anim in glb.json['animations']:
        for channel in anim['channels']:
            target = channel['target']
            j = target['node']
            bone = glb.json['nodes'][j]['name']
            left = ' L ' in bone
            arm = bone in ('Bip01 L UpperArm', 'Bip01 L Forearm', 'Bip01 L Hand')
            if target['path'] != 'rotation' or not (bone in flex or arm):
                continue
            if left and anim is not thrust:
                continue
            sampler = anim['samplers'][channel['sampler']]
            ts = glb.accessor(sampler['input']).ravel().astype(float)
            q = glb.accessor(sampler['output'])
            if arm:
                q = ease_free_arm(ts, q)
            else:
                rest = Rotation.from_quat(model.rest[j][1])
                rot = Rotation.from_quat(q)
                amount = np.minimum(fade((ts - .05) / .063), fade((.76 - ts) / .067)) if left else np.ones(len(ts))
                change = (rot * rest.inv()).as_rotvec() * flex[bone] * amount[:, None]
                q = (Rotation.from_rotvec(change) * rot).as_quat()
            sampler['output'] = glb.append_accessor(normalize(q), 'VEC4')


if __name__ == '__main__':
    mode, src, dst = sys.argv[1:]
    glb = Glb(src)
    rig = Model(glb)
    thrust = next(a for a in glb.json['animations'] if a['name'] == CLIP)
    ids = {node.get('name'): i for i, node in enumerate(glb.json['nodes'])}
    {'turn': turn, 'finish': finish}[mode](glb, rig, thrust, ids)
    glb.write(dst)

