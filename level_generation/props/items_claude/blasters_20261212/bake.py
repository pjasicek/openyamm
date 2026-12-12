"""Append the solo blaster clips to the Whirlwind bake, with matching release keys."""
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'crossbow_set_20261114/scripts'))
import bake_crossbow_clips as xb

# The pistol's build axes before export_mesh.py's lift in the fist. The long models share its right grip.
LIFT = xb.rot_z(10)
SUPPORT = np.array([12.5, 0.0, 0.0])


class Rig(xb.Rig):
    def hand_targets(self, eye, pose):
        frame = pose.matrix()
        frame[:3, 3] = eye + pose.pos
        right = frame.copy()
        right[:3, :3] = frame[:3, :3] @ LIFT.T
        left = frame.copy()
        left[:3, 3] += frame[:3, :3] @ SUPPORT
        return right @ np.linalg.inv(self.weapon_local), left @ np.linalg.inv(self.torch_local)


def clips(arms, keys, supported):
    idle = (xb.Pose((10, -12.6, -18.5), yaw=14, pitch=-6, roll=-6, twist=24) if supported else
            xb.Pose((12, -12, -23), yaw=16, pitch=-6, roll=-9))
    aim = (xb.Pose((7, -12.1, -19), yaw=5, pitch=0, twist=24) if supported else
           xb.Pose((7, -10.8, -27), yaw=6, pitch=4))
    kick = aim.moved(dz=2.2, dy=0.4, pitch=4, roll=-1) if supported else aim.moved(dz=1.6, dy=0.9, pitch=11, roll=-4)
    shot = [(0, idle, 'smooth'), (0.1, aim, 'smooth'), (5/30, kick, 'out'),
            (0.3, aim.moved(dy=-0.35, pitch=-1.5), 'smooth'), (0.5, idle, 'smooth')]
    for action, length, events, body, motion, cast in xb.plan(arms, keys):
        # Walk and run follow the crossbow's bob relative to this model's rest pose.
        if action == 'attack':
            length = shot[-1][0]
            events = [[0, 'Blend: 2'], [0.1, 'Release'], [0.4, 'a:R']]
            pose = lambda t: xb.track(shot, t)
        elif cast:
            pose = lambda t: xb.CARRY.moved(dy=-2, dx=0.2 * np.sin(2*t))
        elif action in ('equip', 'unequip'):
            lowered = idle.moved(dy=-10, pitch=-26, dz=6)
            arc = [(0, lowered, 'smooth'), (0.7, idle, 'out')] if action == 'equip' else [
                (0, idle, 'smooth'), (0.6, lowered, 'in')]
            pose = lambda t, arc=arc: xb.track(arc, t)
        elif action.startswith('block'):
            pose = lambda t, motion=motion: motion(t).moved(dy=-3)
        else:
            pose = lambda t, motion=motion: xb.Pose.of(idle.values() + motion(t).values() - xb.IDLE.values())
        yield action, length, events, body, pose, cast if supported else cast or 'onehandidle'


def main(source, source_keys, target, target_keys):
    if Path(source).resolve() == Path(target).resolve() or Path(source_keys).resolve() == Path(target_keys).resolve():
        raise ValueError('Write the blaster bake to separate output files')
    doc, data = xb.load_glb(source)
    keys = json.loads(Path(source_keys).read_text())
    arms = xb.Arms(doc, data)
    rig = Rig(arms)
    writer = xb.Writer(doc, data)
    for prefix in ('blaster', 'rifle'):
        for action, length, events, body, pose, left in clips(arms, keys, prefix == 'rifle'):
            name = prefix + action
            assert name not in arms.clips, 'Start with the pre-blaster arms'
            times, pos, rot, scale, misses = xb.bake_clip(rig, body, length, pose, left)
            worst = max(v[0] for v in misses.values())
            print(f'{name}: wrist error {worst:.3f}')
            assert worst < 0.01, (name, misses)
            writer.animation(name, arms, times, pos, rot, scale)
            keys[name] = {'length': length, 'keys': [[0, 'start'], *events, [length, 'end']]}
    xb.save_glb(target, doc, writer.blob)
    Path(target_keys).write_text(json.dumps(keys, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:])
